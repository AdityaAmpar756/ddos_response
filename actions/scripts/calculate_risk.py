from st2common.runners.base_action import Action

class CalculateRisk(Action):

    def run(self, ip_data, severity, port):

        ip = ip_data.get("ip")
        reputation = ip_data.get("reputation", 0)
        country = ip_data.get("country", "unknown")

        risk_score = 0

        # severity weight
        risk_score += severity * self.config.get("severity_weight", 2)

        # reputation
        risk_score += reputation * self.config.get("reputation_weight", 3)

        # critical port
        if port in self.config.get("critical_ports", [22,80,443]):
            risk_score += 20

        # action decision
        if risk_score >= 80:
            action = "block"
        elif risk_score >= 50:
            action = "ratelimit"
        elif risk_score >= 20:
            action = "monitor"
        else:
            action = "ignore"

        return {
            "ip": ip,
            "risk_score": risk_score,
            "action": action,
            "country": country,
            "reputation": reputation
        }
