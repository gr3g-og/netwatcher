# 🕵️ NetWatcher — Simple Periodic Network Scanner

**NetWatcher** is a lightweight, multi-threaded Python 3 tool for continuous host discovery and port checking on your local subnet.  
It periodically scans the network using fast TCP connect probes, recording each device’s **first seen**, **last seen**, and **open ports** into a persistent `devices.csv` file.

---

## ⚠️ Legal & Ethical Notice

> **Use this tool responsibly.**  
> Run it **only** on networks you own or have **explicit written permission** to test.  
> Unauthorized scanning may violate local laws or your ISP/network provider’s terms of service.

---

## ✨ Features

- 🔄 **Periodic Scanning:** Runs continuously with a configurable scan interval.  
- ⚡ **Multi-threaded Performance:** Uses concurrent threads for fast scanning.  
- 🧾 **Persistent History:** Logs every detected device to `devices.csv` with timestamps.  
- 💡 **Simple Configuration:** All settings are defined at the top of the script.  
- 🧩 **Dependency-Free:** Uses only Python’s standard library — no external packages.

---

## 🧠 How It Works

1. Iterates through all usable IPs in a target subnet (e.g. `192.168.1.0/24`).
2. Tries connecting to a small list of common TCP ports (`22, 80, 443, 445` by default).
3. If any port connects successfully, the host is considered **online**.
4. Updates or creates a record in `devices.csv` with:
   - `ip`
   - `mac` *(placeholder, currently unused)*
   - `first_seen`
   - `last_seen`
   - `ports` *(space-separated list of open ports ever detected)*

---

## 🧰 Requirements

- Python **3.7+**
- Works on Linux, macOS, and Windows
- No dependencies outside the Python standard library

---

## 🚀 Usage

1. **Save the script:**

   Save the provided code as `netwatcher.py`.

2. **Configure the network:**

   Edit the constants at the top of the file to match your environment:

   ```python
   SUBNET = "192.168.1.0/24"   # Change to your network
   PORTS_TO_CHECK = [22, 80, 443, 445]
   SCAN_INTERVAL = 300         # 5 minutes between scans
   ```

3. **Run the script:**

   ```bash
   python3 netwatcher.py
   ```

   You’ll see live output like:

   ```
   [2025-10-22T14:16:02Z] NEW 192.168.1.10 open_ports=[80, 443]
   [2025-10-22T14:21:05Z] SEEN 192.168.1.1 open_ports=[22]
   ```

4. **Run in background (optional):**

   ```bash
   nohup python3 netwatcher.py >> netwatcher.log 2>&1 &
   ```

---

## ⚙️ Configuration Reference

| Constant         | Default              | Description                         |
| ---------------- | -------------------- | ----------------------------------- |
| `SUBNET`         | `"192.168.1.0/24"`   | Target network in CIDR format       |
| `PORTS_TO_CHECK` | `[22, 80, 443, 445]` | TCP ports to probe                  |
| `THREADS`        | `100`                | Number of concurrent worker threads |
| `TIMEOUT`        | `0.4`                | Socket timeout in seconds           |
| `SCAN_INTERVAL`  | `300`                | Delay between scans (seconds)       |
| `CSV_FILE`       | `"devices.csv"`      | Output file for device history      |

---

## 📊 Output Example

| ip           | mac | first_seen                  | last_seen                   | ports  |
| ------------ | --- | --------------------------- | --------------------------- | ------ |
| 192.168.1.1  |     | 2025-10-22T14:16:02.567890Z | 2025-10-22T14:21:05.123456Z | 22 80  |
| 192.168.1.10 |     | 2025-10-22T14:17:44.102310Z | 2025-10-22T14:22:02.891456Z | 80 443 |

---

## 🧩 Extending NetWatcher

You can easily extend the script to:

- 🪪 Collect MAC addresses via `arp -n` or `scapy` *(root required)*
- 🗃️ Store results in SQLite instead of CSV
- 📡 Integrate with Nmap for deeper scanning
- 🕰️ Visualize results in a web dashboard or Grafana
- 🪶 Add logging & configuration files (argparse, YAML/TOML)

---

## 🧱 Example systemd Service (Linux)

To run NetWatcher continuously on a server:

Create `/etc/systemd/system/netwatcher.service`:

```ini
[Unit]
Description=NetWatcher Periodic Network Scanner
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
User=youruser
ExecStart=/usr/bin/python3 /path/to/netwatcher.py
Restart=on-failure

[Install]
WantedBy=multi-user.target
```

Then enable & start it:

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now netwatcher.service
```

---

## ⚠️ Limitations

- Detects devices only after the script starts running (no historical data).  
- Devices with firewalls or closed ports may be missed.  
- Does not record disconnection times directly — `last_seen` reflects last detection.  
- Only performs TCP connect checks — no ICMP/ARP discovery.

---

## 🤝 Contributing

Pull requests, bug reports, and feature suggestions are welcome.  
If you enhance functionality (e.g., MAC lookup, database logging, web dashboard), please include documentation updates.

1. Fork the repo  
2. Create your feature branch  
3. Commit your changes  
4. Submit a pull request  

---

## 📜 License

This project is released under the **MIT License**.
