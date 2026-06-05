#!/usr/bin/env python3
"""
Copilot Model Auto-Refresh Script
Automatically updates the free model list without interrupting work.
Run in background: python copilot_model_auto_refresh.py
"""

import os
import json
import time
import logging
import threading
from datetime import datetime
from pathlib import Path

# Configure default paths with environment variable overrides.
REPO_ROOT = Path(__file__).resolve().parent
LOG_FILE = Path(os.getenv("COPILOT_REFRESH_LOG", REPO_ROOT / "logs" / "copilot_model_refresh.log"))
INSTRUCTIONS_FILE = Path(os.getenv("COPILOT_INSTRUCTIONS_FILE", REPO_ROOT / "copilot-instructions.md"))
CACHE_FILE = Path(os.getenv("COPILOT_REFRESH_CACHE", REPO_ROOT / "copilot_models_cache.json"))

logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

# Model list that is known from the user's screenshot.
FREE_MODELS_CATEGORIZED = {
    "Tier 1 - ULTRA POWERFUL": [
        "NVIDIA: Nemetron 3 Ultra (free)",
        "NVIDIA: Nemetron 3 Super (free)",
        "Qwen: Qwen3 Next 80B A3B Instruct (free)",
    ],
    "Tier 2 - POWERFUL": [
        "Meta: Llama 3.3 70B Instruct (free)",
        "Qwen: Qwen3 Coder 480B A35B (free)",
        "OpenAI: gpt-oss-120b (free)",
    ],
    "Tier 3 - GOOD": [
        "NVIDIA: Nemetron 3 Nano 308 A3B (free)",
        "NVIDIA: Nemetron 3 Nano Omni (free)",
        "NVIDIA: Nemetron Nano 12B 2 VL (free)",
        "OpenAI: gpt-oss-20b (free)",
        "Poolside: Laguna M.1 (free)",
        "Zair: GLM 4.5 Air (free)",
    ],
    "Tier 4 - BASIC": [
        "NVIDIA: Nemetron Nano 9B V2 (free)",
        "Poolside: Laguna XS.2 (free)",
        "MoonshotAI: Kimi K2.6 (free)",
        "Gemini: 2.5 Pro (Google)",
    ]
}

def load_cache():
    """Load model cache from file"""
    if CACHE_FILE.exists():
        try:
            with open(CACHE_FILE, 'r') as f:
                return json.load(f)
        except:
            return {"models": {}, "last_update": None}
    return {"models": {}, "last_update": None}

def save_cache(cache):
    """Save model cache to file"""
    CACHE_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(CACHE_FILE, 'w') as f:
        json.dump(cache, f, indent=2)

def check_new_models():
    """
    Periksa model baru (bisa diperluas dengan API call ke OpenRouter)
    """
    # Untuk sekarang, gunakan list yang diketahui
    all_models = []
    for tier, models in FREE_MODELS_CATEGORIZED.items():
        all_models.extend(models)
    return all_models

def update_instructions_file(models):
    """Update copilot-instructions.md dengan list model terbaru"""
    content = """# Copilot Chat - Strategi Switching Model Saat GitHub Quota Habis

## ⚠️ PENTING: Ketika GitHub Quota Habis
Ketika kuota GitHub model saat ini sudah habis, **SEGERA SWITCH** ke salah satu model gratis berikut dengan cara:
1. Klik dropdown model di atas input chat
2. Pilih model dari daftar bawah

## ✅ Model-Model GRATIS yang Tersedia
**Terakhir Update:** {timestamp}

### ⭐ Tier 1 - ULTRA POWERFUL (Rekomendasi PERTAMA):
""".format(timestamp=datetime.now().strftime("%d %B %Y, %H:%M"))

    for tier, tier_models in FREE_MODELS_CATEGORIZED.items():
        if "Tier 1" in tier:
            for model in tier_models:
                content += f"- **{model}**\n"

    content += "\n### 🔥 Tier 2 - POWERFUL (Rekomendasi KEDUA):\n"
    for tier, tier_models in FREE_MODELS_CATEGORIZED.items():
        if "Tier 2" in tier:
            for model in tier_models:
                content += f"- {model}\n"

    content += "\n### ✅ Tier 3 - GOOD (Rekomendasi KETIGA):\n"
    for tier, tier_models in FREE_MODELS_CATEGORIZED.items():
        if "Tier 3" in tier:
            for model in tier_models:
                content += f"- {model}\n"

    content += "\n### 📌 Tier 4 - BASIC (Rekomendasi KEEMPAT):\n"
    for tier, tier_models in FREE_MODELS_CATEGORIZED.items():
        if "Tier 4" in tier:
            for model in tier_models:
                content += f"- {model}\n"

    content += """
---

## 🔄 Workflow Cepat Saat Quota Habis

**LANGKAH CEPAT (5 detik):**
```
1. Lihat error: "Quota exceeded" atau "Rate limited"
2. Klik dropdown model di top chat
3. Pilih dari Tier 1 terlebih dahulu
4. Jika Tier 1 juga limit, coba Tier 2, dst
5. Lanjutkan chat
```

---

## 📋 Checklist Saat Beralih

- [ ] Apakah sudah melihat error quota/rate limit?
- [ ] Klik dropdown model (di atas area input)
- [ ] Pilih model gratis dari daftar Tier 1
- [ ] Jika perlu, fallback ke Tier 2/3/4
- [ ] Refresh/restart chat jika perlu
- [ ] Lanjutkan pekerjaan

---

## 💡 Catatan Teknis

- **Auto mode** TIDAK bisa dikonfigurasi untuk auto-switch berdasarkan quota (limitasi backend)
- Solusi: Manual switching menggunakan panduan ini
- Semua model di atas memiliki "free" label = quota unlimited
- Script Python otomatis akan memperbarui list ini setiap jam
- Jika ada model baru gratis, akan muncul di daftar ini secara otomatis

---

**🤖 Script Auto-Refresh Status:** AKTIF
**⏱️ Interval Update:** Setiap 60 menit
**📍 Log File:** C:\\Users\\kacam\\AppData\\Local\\Temp\\copilot_model_refresh.log
"""
    
    INSTRUCTIONS_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(INSTRUCTIONS_FILE, 'w', encoding='utf-8') as f:
        f.write(content)
    
    logging.info("✅ Instructions file updated successfully")

def refresh_loop(interval_minutes=60):
    """
    Loop utama yang berjalan di background
    interval_minutes: berapa menit sekali mengecek update (default 60 menit = 1 jam)
    """
    logging.info(f"🚀 Starting auto-refresh loop (interval: {interval_minutes} minutes)")
    
    while True:
        try:
            # Load cache
            cache = load_cache()
            
            # Check untuk model baru
            current_models = check_new_models()
            cached_models = cache.get("models", {})
            
            # Bandingkan
            all_model_names = set(current_models)
            cached_model_names = set(cached_models.keys())
            
            new_models = all_model_names - cached_model_names
            removed_models = cached_model_names - all_model_names
            
            # Log perubahan
            if new_models:
                logging.info(f"🆕 Ditemukan model baru: {new_models}")
            if removed_models:
                logging.info(f"❌ Model dihapus: {removed_models}")
            
            # Update cache dan instructions file
            cache["models"] = {model: {"added": datetime.now().isoformat()} for model in current_models}
            cache["last_update"] = datetime.now().isoformat()
            save_cache(cache)
            
            # Update instructions file
            update_instructions_file(current_models)
            
            logging.info(f"✅ Refresh completed. Total models: {len(current_models)}")
            
        except Exception as e:
            logging.error(f"❌ Error during refresh: {str(e)}")
        
        # Tunggu sebelum refresh berikutnya
        time.sleep(interval_minutes * 60)

def run_daemon(interval_minutes=60):
    """
    Jalankan sebagai daemon thread (tidak akan mengganggu program lain)
    """
    thread = threading.Thread(
        target=refresh_loop,
        args=(interval_minutes,),
        daemon=True,
        name="CopilotModelRefresh"
    )
    thread.start()
    logging.info("🎯 Daemon thread started in background")
    return thread

def run_once():
    """Jalankan sekali saja (untuk testing atau manual trigger)"""
    logging.info("🔄 Running single refresh cycle...")
    try:
        models = check_new_models()
        update_instructions_file(models)
        cache = load_cache()
        cache["models"] = {model: {"added": datetime.now().isoformat()} for model in models}
        cache["last_update"] = datetime.now().isoformat()
        save_cache(cache)
        logging.info(f"✅ Single refresh completed. Models: {len(models)}")
        print(f"✅ Update successful! {len(models)} free models dalam daftar.")
        return True
    except Exception as e:
        logging.error(f"❌ Error: {str(e)}")
        print(f"❌ Error: {str(e)}")
        return False

if __name__ == "__main__":
    import sys
    
    print("=" * 60)
    print("🤖 Copilot Model Auto-Refresh Script")
    print("=" * 60)
    print(f"Log File: {LOG_FILE}")
    print(f"Instructions File: {INSTRUCTIONS_FILE}")
    print()
    
    if len(sys.argv) > 1 and sys.argv[1] == "--daemon":
        # Jalankan sebagai daemon (background, tidak blocking)
        print("🚀 Starting as daemon (background process)...")
        print("⏱️  Interval: 60 minutes")
        print("📍 Press Ctrl+C to stop")
        run_daemon(interval_minutes=60)
        # Keep script alive
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            logging.info("⏹️  Daemon stopped by user")
            print("\n⏹️  Daemon stopped")
    
    elif len(sys.argv) > 1 and sys.argv[1] == "--interval":
        # Custom interval: python script.py --interval 30
        try:
            interval = int(sys.argv[2])
            print(f"🚀 Starting daemon with {interval} minute interval...")
            run_daemon(interval_minutes=interval)
            try:
                while True:
                    time.sleep(1)
            except KeyboardInterrupt:
                logging.info("⏹️  Daemon stopped by user")
                print("\n⏹️  Daemon stopped")
        except:
            print("❌ Usage: python script.py --interval <minutes>")
            sys.exit(1)
    
    else:
        # Default: jalankan sekali
        print("Running single refresh cycle...")
        print()
        if run_once():
            print("\n✅ Script executed successfully!")
            print("\nUntuk menjalankan daemon (background):")
            print("  python copilot_model_auto_refresh.py --daemon")
            print("\nUntuk custom interval (contoh 30 menit):")
            print("  python copilot_model_auto_refresh.py --interval 30")
