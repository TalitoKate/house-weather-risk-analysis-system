import re

class AddressValidator:
    @staticmethod
    def is_valid(address: str) -> bool:
        if not address or not address.strip():
            return False
        if not re.search(r"[A-Za-z0-9]", address):
            return False
        return True 