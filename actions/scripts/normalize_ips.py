from st2common.runners.base_action import Action

class NormalizeIPs(Action):

    def run(self, src_ips):

        clean = list(set(src_ips))

        return clean
