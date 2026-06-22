class IPv4Iterator:
    def __init__(self, startIp: str):
        self.current = self._ip_to_int(startIp)
        self.maxIp = self._ip_to_int("255.255.255.255")

    def hasNext(self, ) -> bool:
        return self.current <= self.maxIp

    def next(self, ) -> str:
        ip = self.current
        self.current += 1
        return self._int_to_ip(ip)

    def _ip_to_int(self, ip: str) -> int:
        parts = ip.split(".")

        return (int(parts[0]) << 24) + (int(parts[1]) << 16) + (int(parts[2]) << 8) + int(parts[3])
    
    def _int_to_ip(self, num: int) -> str:
        a = (num >> 24) & 255
        b = (num >> 16) & 255
        c = (num >> 8) & 255
        d = num & 255
        return f"{a}.{b}.{c}.{d}"


class CIDRIterator:
    MAX_IP = (1 << 32) - 1

    def __init__(self, cidr: str, step: int):
        if step <= 0:
            raise ValueError("step must be positive")
        ip, prefix = cidr.split("/")

        host_bits = 32 - int(prefix)
        host_mask = (1 << host_bits) - 1
        network_mask = ~host_mask & self.MAX_IP
        min_ip = self._ip_to_int(ip) & network_mask
        self.current = min_ip
        self.max_ip = min_ip + host_mask
        self.step = step

    def hasNext(self, ) -> bool:
        return self.current <= self.max_ip

    def next(self, ) -> str:
        if not self.hasNext():
            raise StopIteration

        ip = self.current
        self.current += self.step
        return self._int_to_ip(ip)

    def _ip_to_int(self, ip: str) -> int:
        parts = ip.split(".")

        return (int(parts[0]) << 24) + (int(parts[1]) << 16) + (int(parts[2]) << 8) + int(parts[3])

    def _int_to_ip(self, num: int) -> str:
        a = (num >> 24) & 255
        b = (num >> 16) & 255
        c = (num >> 8) & 255
        d = num & 255
        return f"{a}.{b}.{c}.{d}"
    

class IPv6Iterator:
    def __init__(self, startIp: str, step: int):
        if step <= 0:
            raise ValueError("step must be positive")
        self.max_ip = (1 << 128) - 1
        self.step = step
        self.current = self._ip_to_int(startIp)

    def hasNext(self, ) -> bool:
        return self.current <= self.max_ip

    def next(self, ) -> str:
        if not self.hasNext():
            raise StopIteration
        
        ip = self.current
        self.current+=self.step
        return self._int_to_ip(ip)

    def _ip_to_int(self, ip: str) -> int:
        hex_str = ip.replace(".", "")
        return int(hex_str, 16)
    
    def _int_to_ip(self, num: int) -> str:
        hex_str = f"{num:032x}" # or hex(num)[2:].zfill(32)
        parts = [hex_str[i:i+4] for i in range(0, 32, 4)]
        return ".".join(parts)