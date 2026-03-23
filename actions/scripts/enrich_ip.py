from st2common.runners.base_action import Action
import requests


class EnrichIP(Action):

    def __init__(self, config):
        super(EnrichIP, self).__init__(config)

    def run(self, ip):

        API_KEY = "3773c1e4961a4f628c6d576421c6a1d6970818f70a6fede6655652f3b1e269a308ef584c0cbcea2d"

        # -------------------
        # AbuseIPDB request
        # -------------------

        headers = {
            "Key": API_KEY,
            "Accept": "application/json"
        }

        url = f"https://api.abuseipdb.com/api/v2/check?ipAddress={ip}"

        try:

            response = requests.get(url, headers=headers, timeout=5)
            data = response.json()["data"]

            reputation = data["abuseConfidenceScore"]

        except Exception:

            reputation = 0

        # -------------------
        # Geo lookup
        # -------------------

        try:

            geo = requests.get(
                f"http://ip-api.com/json/{ip}",
                timeout=5
            ).json()

            country = geo.get("countryCode", "unknown")
            asn = geo.get("as", None)

        except Exception:

            country = "unknown"
            asn = None

        # -------------------
        # Botnet heuristic
        # -------------------

        botnet = False

        if reputation >= 80:
            botnet = True

        return {
            "ip": ip,
            "country": country,
            "asn": asn,
            "reputation": reputation,
            "botnet": botnet
        }
