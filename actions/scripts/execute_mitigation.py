from st2common.runners.base_action import Action
import subprocess


class ExecuteMitigation(Action):

    def run(self, results, victim_host):

        blocked = []
        ratelimited = []
        monitored = []
        ignored = []

        for r in results:
            ip = r.get("ip")
            action = r.get("action")

            if action == "block":
                blocked.append(ip)

            elif action == "ratelimit":
                ratelimited.append(ip)

            elif action == "monitor":
                monitored.append(ip)

            else:
                ignored.append(ip)

        # ----- BLOCK IPS USING IPSET -----
        for ip in blocked:
            cmd = f"sudo ipset add ddos_blocklist {ip} -exist"
            subprocess.run(["ssh", f"ampar@{victim_host}", cmd])

            # FIXED: correct ipset save syntax
            subprocess.run(["ssh", f"ampar@{victim_host}", "sudo ipset save > blacklist.conf"])

            with open("/var/log/st2/blacklisting.log", "a") as f:
                f.write(f"{ip}\n")

        # ----- RATE LIMIT USING IPSET (NOT IPTABLES PER IP) -----
        for ip in ratelimited:
            # FIXED: add IP to ratelimit set (iptables rule should already exist)
            cmd = f"sudo ipset add ddos_ratelimit {ip} -exist"
            subprocess.run(["ssh", f"ampar@{victim_host}", cmd])

            subprocess.run(["ssh", f"ampar@{victim_host}", "sudo ipset save > ratelimit.conf"])

            with open("/var/cache/ratelimit.cache", "a") as r:
                r.write(f"{ip}\n")

        # ----- MONITOR -----
        for ip in monitored:
            pass

        return {
            "blocked": blocked,
            "ratelimited": ratelimited,
            "monitored": monitored,
            "ignored": ignored
        }
