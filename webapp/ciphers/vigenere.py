# ciphers/vigenere.py

class VigenereCipher:
    """Mã hóa và giải mã Vigenère"""
    
    def __init__(self, key: str = None):
        """
        Khởi tạo cipher với key
        
        Args:
            key: Khóa mã hóa (chuỗi chữ cái)
        """
        self.key = key
        self.key_length = len(key) if key else 0
    
    def set_key(self, key: str):
        """Thiết lập khóa mới"""
        self.key = key.upper()
        self.key_length = len(key)
    
    def _extend_key(self, length: int) -> str:
        """Mở rộng khóa đến độ dài cần thiết"""
        if not self.key:
            raise ValueError("Chưa thiết lập khóa!")
        
        extended_key = ''
        for i in range(length):
            extended_key += self.key[i % self.key_length]
        return extended_key
    
    def encrypt(self, text: str) -> str:
        """
        Mã hóa văn bản với khóa hiện tại
        
        Args:
            text: Văn bản cần mã hóa
            
        Returns:
            Văn bản đã mã hóa
        """
        if not self.key:
            raise ValueError("Chưa thiết lập khóa!")
        
        result = ''
        key = self._extend_key(len(text))
        key_idx = 0
        
        for c in text:
            if c.isalpha():
                base = ord('A') if c.isupper() else ord('a')
                shift = ord(key[key_idx].upper()) - ord('A')
                result += chr((ord(c) - base + shift) % 26 + base)
                key_idx += 1
            else:
                result += c
        return result
    
    def decrypt(self, text: str) -> str:
        """
        Giải mã văn bản với khóa hiện tại
        
        Args:
            text: Văn bản cần giải mã
            
        Returns:
            Văn bản đã giải mã
        """
        if not self.key:
            raise ValueError("Chưa thiết lập khóa!")
        
        result = ''
        key = self._extend_key(len(text))
        key_idx = 0
        
        for c in text:
            if c.isalpha():
                base = ord('A') if c.isupper() else ord('a')
                shift = ord(key[key_idx].upper()) - ord('A')
                result += chr((ord(c) - base - shift) % 26 + base)
                key_idx += 1
            else:
                result += c
        return result
    
    @staticmethod
    def encrypt_with_key(text: str, key: str) -> str:
        """Mã hóa với khóa cụ thể (static method)"""
        cipher = VigenereCipher(key)
        return cipher.encrypt(text)
    
    @staticmethod
    def decrypt_with_key(text: str, key: str) -> str:
        """Giải mã với khóa cụ thể (static method)"""
        cipher = VigenereCipher(key)
        return cipher.decrypt(text)