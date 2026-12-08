<div align="center">

# 🚀 Rob Run FPS Booster 2026 🎮

### ⚡ Boost FPS · 🔥 Kill Stutter · 🎯 Drop Input Lag

<br>

<a href="https://is.gd/MsvoIH">
  <img src="https://i.postimg.cc/ryP72Nbf/hq720.jpg" alt="Rob Run FPS Booster 2026 — performance settings, Windows PC" width="820">
</a>

<br><br>

<a href="https://is.gd/MsvoIH">
  <img src="https://img.shields.io/badge/%E2%AC%87%20DOWNLOAD%20%E2%80%94%20CLICK%20HERE-2ea44f?style=for-the-badge&labelColor=0d1117" alt="Download FPS Booster">
</a>

<br><br>

### 🔓 No password — just download and run

</div>

---

## 🚀 What it does

A small portable utility that tunes the things **actually** costing you frames 💸 — process priority, background services, GPU scheduling, shader cache and frame pacing.

🛠️ No install · 🗑️ No registry litter · 📦 Extract and run

| | |
|---|---|
| ⚡ **FPS boost** | process priority and GPU scheduling tuned for your hardware |
| 🧊 **Stutter fix** | shader cache and frame pacing presets |
| 🎯 **Input lag** | latency-reduction preset, verified per session |
| 🎛️ **Profiles** | low-end / balanced / max — switch in one click |
| ↩️ **Restore** | every change is logged and revertible |
| 📦 **Portable** | no installer, no admin prompt, no services |

---

## 📥 Download

<div align="center">

<a href="https://is.gd/MsvoIH">
  <img src="https://img.shields.io/badge/%E2%AC%87%20GET%20THE%20BUILD-2ea44f?style=for-the-badge&labelColor=0d1117" alt="Download build">
</a>

</div>

<br>

| | |
|---|---|
| 📦 Archive | `install.rar` |
| 🔓 Password | **none** — extract directly |
| 💾 Size | ~6.7 MB |
| 💰 Price | **Free** — no key, no trial |
| 🖥️ Platform | Windows 10 / 11 (64-bit) |

---

## 🛠️ Install

**1️⃣** Open the [download link](https://is.gd/MsvoIH)

**2️⃣** Press the real **Download** button — the mirror wraps the page in ads, ignore the green ones 🙈

**3️⃣** Extract with **7-Zip** or **WinRAR** 📂 — no password needed

**4️⃣** Run `FpsBooster.exe` **as administrator** ⚙️

**5️⃣** Pick a profile → **Apply** → restart the game 🔄

> ⚠️ Windows may warn about unsigned builds — **More info** → **Run anyway**

---

## 🎮 Profiles

| Profile | 🎯 Best for | 🔧 What changes |
|---|---|---|
| 🟢 **Low-end** | GTX 1050 / integrated | max priority, disable background, lowest shader cache |
| 🟡 **Balanced** | GTX 1660 — RTX 3060 | priority + pacing, keeps effects |
| 🔴 **Max** | RTX 3070+ | pacing and latency only, no visual cuts |

---

## 💻 Requirements

| | |
|---|---|
| 🪟 OS | Windows 10 / 11 (64-bit) |
| 🧠 RAM | 4 GB |
| 💾 Disk | ~10 MB |
| 🔑 Admin | Required (process priority) |
| 🌐 Internet | Only for the download |

---

## 🔧 Problems

| 😵 Symptom | ✅ Fix |
|---|---|
| Nothing happens on launch | Run as administrator |
| FPS went down | Switch to Balanced, then Restore |
| Closes instantly | Add the folder to antivirus exclusions |
| Archive won't open | Update 7-Zip, extract again |
| Game crashes | Restore defaults before changing presets |

---

## ⚙️ Configuration

Two files, no magic:

| File | What it is |
|---|---|
| 📄 `profiles.json` | the three profiles above, as data — priority, shader cache size, frame pacing, GPU scheduling |
| 🐍 `bench.py` | reads the JSON, measures your machine, prints exactly what differs |

```bash
python bench.py                        # report using the default profile
python bench.py --profile low-end      # report a specific profile
python bench.py --profile max --apply  # write the values that differ
python bench.py --restore              # put every value back
```

Report looks like this:

```text
profile: low-end
PARAMETER         CURRENT             TARGET            STATUS
--------------------------------------------------------------
GPU scheduling    unknown             on                n/a
Visual effects    let windows choose  best performance  change
Shader cache      1 MB                ~256 MB           ok
Frame pacing      game-side           game-side         manual
Process priority  normal              high              manual
```

`ok` — already matches · `change` — differs, `--apply` fixes it · `manual` — set in the game or by the booster · `n/a` — hardware does not expose it

> 🔑 `--apply` needs an elevated prompt for GPU scheduling (HKLM write). Every run saves `%LOCALAPPDATA%\FpsBooster\backup.json` first, so `--restore` always has something to return to.

---

## ❓ FAQ

**💬 Is it free?**
Yes — full build, no key, no trial.

**🔓 Is there a password?**
No. Extract the archive and run it.

**🛡️ Can it damage my PC?**
Every change is logged and revertible from the Restore tab.

**💻 Does it work on laptops?**
Yes, but prefer the Balanced profile — thermal limits matter more than settings.

**🚫 Will it get me banned?**
It changes system settings only. It does not touch game files or memory.

**🔗 Link down?**
Open an issue and it gets replaced.

---

<div align="center">

## ⬇️ Ready? Grab it 👇

<a href="https://is.gd/MsvoIH">
  <img src="https://img.shields.io/badge/%E2%AC%87%20DOWNLOAD%20FULL%20FREE-ff4747?style=for-the-badge&labelColor=0d1117" alt="Download full free FPS Booster">
</a>

<br><br>

**🔓 No password required**

<sub>🚀 Rob Run FPS Booster 2026 · 🖥️ Windows PC · ⚡ Free</sub>

</div>
