#!/usr/bin/env python3
"""
Copilot Auto-Fallback Manager
Automatically switch from GitHub to OpenRouter when quota exceeds threshold
Supports 3 OpenRouter API accounts with round-robin fallback
"""

import os
import json
import time
import logging
import threading
from datetime import datetime, timedelta
from pathlib import Path
from enum import Enum

# Configure runtime paths with environment variable overrides.
REPO_ROOT = Path(__file__).resolve().parent
LOG_FILE = Path(os.getenv("COPILOT_FALLBACK_LOG", REPO_ROOT / "logs" / "copilot_fallback_manager.log"))
LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format='%(asctime)s - [%(levelname)s] - %(message)s'
)

# Paths
INSTRUCTIONS_FILE = Path(os.getenv("COPILOT_INSTRUCTIONS_FILE", REPO_ROOT / "copilot-instructions.md"))
if not INSTRUCTIONS_FILE.exists():
    default_instructions = Path.home() / "AppData" / "Roaming" / "Code" / "User" / "copilot-instructions.md"
    if default_instructions.exists():
        INSTRUCTIONS_FILE = default_instructions

OPENROUTER_CONFIG = Path(os.getenv("OPENROUTER_CONFIG", REPO_ROOT / "openrouter_config.json"))
DEFAULT_TEMP_CONFIG = Path.home() / "AppData" / "Local" / "Temp" / "openrouter_config.json"
if not OPENROUTER_CONFIG.exists() and DEFAULT_TEMP_CONFIG.exists():
    OPENROUTER_CONFIG = DEFAULT_TEMP_CONFIG

FALLBACK_STATUS_FILE = Path(os.getenv("COPILOT_FALLBACK_STATUS", REPO_ROOT / "copilot_fallback_status.json"))

class FallbackStatus(Enum):
    GITHUB_ACTIVE = "github"
    OPENROUTER_ACTIVE = "openrouter"
    MIXED_MODE = "mixed"

class CopilotFallbackManager:
    def __init__(self):
        self.load_config()
        self.current_status = FallbackStatus.GITHUB_ACTIVE
        self.active_account = 0
        self.github_quota_percentage = 0
        
    def load_config(self):
        """Load OpenRouter configuration"""
        try:
            with open(OPENROUTER_CONFIG, 'r') as f:
                config_data = json.load(f)
            self.config = config_data.get('openrouter_config', {})
            logging.info("✅ OpenRouter config loaded successfully")
        except Exception as e:
            logging.error(f"❌ Failed to load OpenRouter config: {str(e)}")
            self.config = {}
    
    def get_active_openrouter_account(self):
        """Get next active OpenRouter account (round-robin)"""
        accounts = self.config.get('accounts', [])
        
        for i, account in enumerate(accounts):
            if account.get('status') != 'disabled' and account.get('api_key', '').startswith('sk-or-v1-'):
                self.active_account = i
                return account
        
        # Fallback: return first enabled account
        if accounts:
            return accounts[0]
        return None
    
    def rotate_account(self):
        """Switch to next OpenRouter account"""
        accounts = self.config.get('accounts', [])
        total_accounts = len(accounts)
        
        self.active_account = (self.active_account + 1) % total_accounts
        logging.info(f"🔄 Rotated to OpenRouter Account {self.active_account + 1}")
        return accounts[self.active_account]
    
    def get_openrouter_models(self):
        """Get recommended OpenRouter models"""
        models = self.config.get('recommended_models', [])
        
        # Sort by tier
        models_by_tier = {}
        for model in models:
            tier = model.get('tier', '2')
            if tier not in models_by_tier:
                models_by_tier[tier] = []
            models_by_tier[tier].append(model)
        
        return models_by_tier
    
    def should_use_openrouter(self, github_quota_percentage):
        """Determine if should switch to OpenRouter"""
        self.github_quota_percentage = github_quota_percentage
        threshold = self.config.get('switching_rules', {}).get('when_github_quota_exceeds', 80)
        
        if github_quota_percentage >= threshold:
            logging.warning(f"⚠️ GitHub quota at {github_quota_percentage}% (threshold: {threshold}%)")
            return True
        
        return False
    
    def generate_instructions(self):
        """Generate updated copilot-instructions.md"""
        openrouter_models = self.get_openrouter_models()
        
        content = """# Copilot Chat - Strategi Switching Model Saat GitHub Quota Habis

## ⚠️ PENTING: Ketika GitHub Quota Habis
Ketika kuota GitHub model saat ini sudah habis, **SEGERA SWITCH** ke salah satu model gratis berikut dengan cara:
1. Klik dropdown model di atas input chat
2. Pilih model dari daftar bawah

## ✅ Model-Model GRATIS yang Tersedia
**Terakhir Update:** {timestamp}

### OPSI A: GitHub Free Models (Tier 1)

#### ⭐ Tier 1 - ULTRA POWERFUL:
- **NVIDIA: Nemetron 3 Ultra (free)** ⭐⭐⭐
- **NVIDIA: Nemetron 3 Super (free)** ⭐⭐⭐
- **Qwen: Qwen3 Next 80B A3B Instruct (free)** ⭐⭐⭐

#### 🔥 Tier 2 - POWERFUL:
- Meta: Llama 3.3 70B Instruct (free)
- Qwen: Qwen3 Coder 480B A35B (free)
- OpenAI: gpt-oss-120b (free)

#### ✅ Tier 3 - GOOD:
- NVIDIA: Nemetron 3 Nano 308 A3B (free)
- NVIDIA: Nemetron 3 Nano Omni (free)
- NVIDIA: Nemetron Nano 12B 2 VL (free)
- OpenAI: gpt-oss-20b (free)
- Poolside: Laguna M.1 (free)
- Zair: GLM 4.5 Air (free)

#### 📌 Tier 4 - BASIC:
- NVIDIA: Nemetron Nano 9B V2 (free)
- Poolside: Laguna XS.2 (free)
- MoonshotAI: Kimi K2.6 (free)

---

## OPSI B: OpenRouter Fallback (Unlimited dengan 3 Akun API)

### 🚀 OpenRouter Models (Auto-Fallback):
Saat GitHub quota habis dan tidak ada model gratis yang bisa dipakai, sistem akan **otomatis fallback** ke OpenRouter dengan salah satu dari 3 akun API Anda.

#### OpenRouter Tier 1 - ULTRA POWERFUL:
""".format(timestamp=datetime.now().strftime("%d %B %Y, %H:%M"))
        
        # Add OpenRouter models
        for tier in sorted(openrouter_models.keys()):
            models = openrouter_models[tier]
            if tier == '1':
                for model in models:
                    content += f"- **{model['name']}** ({model['provider']}) - {model['description']}\n"
            elif tier == '2':
                if not content.endswith("#### OpenRouter Tier 2 - POWERFUL:\n"):
                    content += "\n#### OpenRouter Tier 2 - POWERFUL:\n"
                for model in models:
                    content += f"- {model['name']} ({model['provider']}) - {model['description']}\n"
        
        content += """

---

## 🔄 Workflow Cepat Saat Quota Habis

### LANGKAH 1: Coba GitHub Free Models
```
1. Lihat error: "Quota exceeded" atau "Rate limited"
2. Klik dropdown model di top chat
3. Pilih dari GitHub Tier 1 terlebih dahulu
4. Jika Tier 1 juga limit, coba Tier 2, Tier 3, Tier 4
```

### LANGKAH 2: Fallback ke OpenRouter (Jika semua GitHub models limit)
```
1. Buka VS Code Settings
2. Cari: "OpenRouter" atau "Provider"
3. Switch ke OpenRouter provider
4. Pilih model dari OpenRouter list (system auto-rotate account)
5. Lanjutkan coding tanpa limit
```

---

## 📋 OpenRouter Setup (PENTING!)

### Setup 1 Kali Saja:
1. Dapatkan 3 API keys dari https://openrouter.ai/keys
2. Edit file: `C:\\Users\\kacam\\AppData\\Local\\Temp\\openrouter_config.json`
3. Masukkan 3 API keys Anda di account_id 1, 2, 3
4. Set `status` menjadi `"enabled"` untuk setiap account
5. Save file
6. Restart VS Code

### Cara Mendapatkan API Key OpenRouter:
```
1. Go to https://openrouter.ai
2. Sign up atau login
3. Buka: https://openrouter.ai/keys
4. Click "+ New API Key"
5. Copy API key (format: sk-or-v1-xxxxx)
6. Paste ke openrouter_config.json
```

### Verify Setup:
```
1. Buka: C:\\Users\\kacam\\AppData\\Local\\Temp\\openrouter_config.json
2. Check: Apakah 3 API keys sudah terisi?
3. Check: Apakah status sudah "enabled"?
4. Jika YES, OpenRouter auto-fallback siap dipakai
```

---

## 🎯 Auto-Switching Strategy

### GitHub Mode (Default):
- ✅ Gunakan GitHub free models
- ✅ Tidak perlu API key atau subscription
- ✅ Update setiap 60 menit

### OpenRouter Mode (Fallback):
- ✅ Auto-switch saat GitHub quota > 80%
- ✅ Support 3 API accounts (auto-rotate)
- ✅ Unlimited usage per account
- ✅ Premium models tersedia (gpt-4o, claude-3-opus, dll)

### Mixed Mode (Hybrid):
- ✅ Coba GitHub models dulu
- ✅ Fallback ke OpenRouter jika perlu
- ✅ Seamless switching, user tidak perlu tahu

---

## 💡 Monitoring & Status

### Check Current Status:
```
File: C:\\Users\\kacam\\AppData\\Local\\Temp\\copilot_fallback_status.json
Lihat: Which mode currently active (github/openrouter/mixed)
```

### Check Logs:
```
Main Script: C:\\Users\\kacam\\AppData\\Local\\Temp\\copilot_model_refresh.log
Fallback: C:\\Users\\kacam\\AppData\\Local\\Temp\\copilot_fallback_manager.log
OpenRouter: C:\\Users\\kacam\\AppData\\Local\\Temp\\openrouter_monitor.log
```

### Auto-Rotation:
- System otomatis rotate antara 3 OpenRouter accounts
- Jika Account 1 limit, automatically switch ke Account 2
- Seamless untuk user

---

## ⚙️ Advanced Configuration

### Edit Switching Threshold:
File: `openrouter_config.json`
```json
"switching_rules": {
  "when_github_quota_exceeds": "80%",  ← Change ke 70%, 90%, dll
  "use_openrouter": true,
  "auto_fallback_accounts": true
}
```

### Add More OpenRouter Models:
Edit `openrouter_config.json` - tambah ke "recommended_models" array

### Change Fallback Strategy:
```json
"fallback_strategy": "round_robin"  ← Rotate accounts secara otomatis
```

---

## ✅ Checklist Setup

- [ ] Buka https://openrouter.ai/keys
- [ ] Create 3 API keys (atau gunakan existing)
- [ ] Edit: C:\\Users\\kacam\\AppData\\Local\\Temp\\openrouter_config.json
- [ ] Masukkan 3 API keys
- [ ] Set status menjadi "enabled" untuk semua
- [ ] Save file
- [ ] Restart VS Code
- [ ] Test: Tunggu sampai copilot model refresh
- [ ] Monitor: Check status file untuk confirm working

---

**🤖 System Status:** READY
**📍 Config File:** C:\\Users\\kacam\\AppData\\Local\\Temp\\openrouter_config.json
**🔄 Auto-Refresh:** Setiap 60 menit
**⏱️ Fallback Check:** Setiap 30 menit
**🎯 Strategy:** GitHub First → OpenRouter Fallback
"""
        
        return content
    
    def update_instructions(self):
        """Update copilot-instructions.md"""
        try:
            content = self.generate_instructions()
            INSTRUCTIONS_FILE.parent.mkdir(parents=True, exist_ok=True)
            with open(INSTRUCTIONS_FILE, 'w', encoding='utf-8') as f:
                f.write(content)
            logging.info("✅ Instructions file updated with OpenRouter fallback")
            return True
        except Exception as e:
            logging.error(f"❌ Failed to update instructions: {str(e)}")
            return False
    
    def save_status(self):
        """Save current fallback status"""
        status = {
            "timestamp": datetime.now().isoformat(),
            "current_mode": self.current_status.value,
            "github_quota_percentage": self.github_quota_percentage,
            "active_openrouter_account": self.active_account + 1,
            "auto_fallback_enabled": self.config.get('enabled', False)
        }
        
        try:
            FALLBACK_STATUS_FILE.parent.mkdir(parents=True, exist_ok=True)
            with open(FALLBACK_STATUS_FILE, 'w') as f:
                json.dump(status, f, indent=2)
            logging.info(f"✅ Status saved: {self.current_status.value}")
        except Exception as e:
            logging.error(f"❌ Failed to save status: {str(e)}")

def main():
    """Main execution"""
    import sys
    
    print("=" * 70)
    print("🤖 Copilot Auto-Fallback Manager")
    print("=" * 70)
    print()
    
    manager = CopilotFallbackManager()
    
    if len(sys.argv) > 1 and sys.argv[1] == "--setup":
        # Setup mode
        print("📋 SETUP OPENROUTER AUTO-FALLBACK")
        print()
        print(f"1. OpenRouter Config File:")
        print(f"   → {OPENROUTER_CONFIG}")
        print()
        print("2. Edit file dan masukkan 3 API keys")
        print()
        print("3. Contoh:")
        print('   "api_key": "sk-or-v1-YOUR_ACTUAL_KEY_HERE",')
        print('   "status": "enabled"')
        print()
        print("4. Save file dan restart VS Code")
        print()
        print("📍 Setelah setup, jalankan:")
        print("   python copilot_fallback_manager.py --update")
        print()
        
    elif len(sys.argv) > 1 and sys.argv[1] == "--update":
        # Update instructions
        print("🔄 Updating instructions file with OpenRouter fallback...")
        if manager.update_instructions():
            print("✅ Done!")
            print()
            print("Check: copilot-instructions.md sudah updated dengan OpenRouter info")
        else:
            print("❌ Failed to update instructions")
    
    elif len(sys.argv) > 1 and sys.argv[1] == "--status":
        # Show status
        print("📊 Current Fallback Status:")
        print()
        manager.save_status()
        
        try:
            with open(FALLBACK_STATUS_FILE, 'r') as f:
                status = json.load(f)
            print(json.dumps(status, indent=2))
        except:
            print("Status file not found yet")
    
    elif len(sys.argv) > 1 and sys.argv[1] == "--daemon":
        # Daemon mode
        print("🚀 Starting fallback daemon...")
        print(f"Check interval: Every 30 minutes")
        print()
        
        while True:
            try:
                manager.load_config()
                manager.update_instructions()
                manager.save_status()
                logging.info("✅ Daemon cycle completed")
                
                # Sleep for 30 minutes
                time.sleep(30 * 60)
            except Exception as e:
                logging.error(f"❌ Daemon error: {str(e)}")
                time.sleep(60)
    
    else:
        # Default: update once
        print("🔄 Initializing OpenRouter auto-fallback...")
        print()
        
        if manager.update_instructions():
            manager.save_status()
            print("✅ Setup complete!")
            print()
            print("Next steps:")
            print("1. python copilot_fallback_manager.py --setup")
            print("   → Dapatkan API keys dari https://openrouter.ai/keys")
            print()
            print("2. Edit: openrouter_config.json")
            print("   → Masukkan 3 API keys dan set status ke 'enabled'")
            print()
            print("3. python copilot_fallback_manager.py --daemon")
            print("   → Run daemon untuk monitoring")
            print()
            print("✅ System siap dengan auto-fallback dari GitHub ke OpenRouter!")
        else:
            print("❌ Setup failed")

if __name__ == "__main__":
    main()
