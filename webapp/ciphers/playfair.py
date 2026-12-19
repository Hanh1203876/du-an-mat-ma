# ciphers/playfair.py

from typing import List, Tuple

class PlayfairCipher:
    """Mã hóa và giải mã Playfair"""
    
    def __init__(self, key: str):
        """
        Khởi tạo Playfair với khóa
        
        Args:
            key: Khóa (chuỗi chữ cái)
        """
        self.key = key.upper().replace('J', 'I')
        self.matrix = self._generate_matrix()
    
    def _generate_matrix(self) -> List[List[str]]:
        """Tạo ma trận 5x5 từ khóa"""
        # Xóa các ký tự trùng lặp và 'J'
        key_chars = []
        for c in self.key:
            if c not in key_chars and c.isalpha() and c != 'J':
                key_chars.append(c)
        
        # Thêm bảng chữ cái còn lại
        alphabet = 'ABCDEFGHIKLMNOPQRSTUVWXYZ'
        for c in alphabet:
            if c not in key_chars:
                key_chars.append(c)
        
        # Tạo ma trận 5x5
        matrix = []
        for i in range(5):
            row = []
            for j in range(5):
                row.append(key_chars[i * 5 + j])
            matrix.append(row)
        
        return matrix
    
    def _find_position(self, char: str) -> Tuple[int, int]:
        """Tìm vị trí của ký tự trong ma trận"""
        for i in range(5):
            for j in range(5):
                if self.matrix[i][j] == char:
                    return (i, j)
        return (-1, -1)
    
    def _prepare_text(self, text: str) -> str:
        """Chuẩn bị văn bản để mã hóa/giải mã"""
        text = text.upper().replace('J', 'I')
        text = ''.join(c for c in text if c.isalpha())
        
        # Chèn 'X' giữa các cặp giống nhau
        result = ''
        i = 0
        while i < len(text):
            result += text[i]
            if i + 1 < len(text):
                if text[i] == text[i + 1]:
                    result += 'X'
                else:
                    result += text[i + 1]
                    i += 1
            i += 1
        
        # Thêm 'X' nếu độ dài lẻ
        if len(result) % 2 != 0:
            result += 'X'
        
        return result
    
    def _encrypt_pair(self, char1: str, char2: str) -> Tuple[str, str]:
        """Mã hóa một cặp ký tự"""
        row1, col1 = self._find_position(char1)
        row2, col2 = self._find_position(char2)
        
        if row1 == row2:
            # Cùng hàng - dịch phải
            return (self.matrix[row1][(col1 + 1) % 5],
                    self.matrix[row2][(col2 + 1) % 5])
        elif col1 == col2:
            # Cùng cột - dịch xuống
            return (self.matrix[(row1 + 1) % 5][col1],
                    self.matrix[(row2 + 1) % 5][col2])
        else:
            # Hình chữ nhật - hoán vị
            return (self.matrix[row1][col2],
                    self.matrix[row2][col1])
    
    def _decrypt_pair(self, char1: str, char2: str) -> Tuple[str, str]:
        """Giải mã một cặp ký tự"""
        row1, col1 = self._find_position(char1)
        row2, col2 = self._find_position(char2)
        
        if row1 == row2:
            # Cùng hàng - dịch trái
            return (self.matrix[row1][(col1 - 1) % 5],
                    self.matrix[row2][(col2 - 1) % 5])
        elif col1 == col2:
            # Cùng cột - dịch lên
            return (self.matrix[(row1 - 1) % 5][col1],
                    self.matrix[(row2 - 1) % 5][col2])
        else:
            # Hình chữ nhật - hoán vị
            return (self.matrix[row1][col2],
                    self.matrix[row2][col1])
    
    def encrypt(self, text: str) -> str:
        """
        Mã hóa văn bản
        
        Args:
            text: Văn bản cần mã hóa
            
        Returns:
            Văn bản đã mã hóa
        """
        text = self._prepare_text(text)
        result = ''
        
        for i in range(0, len(text), 2):
            char1 = text[i]
            char2 = text[i + 1] if i + 1 < len(text) else 'X'
            encrypted = self._encrypt_pair(char1, char2)
            result += encrypted[0] + encrypted[1]
        
        return result
    
    def decrypt(self, text: str) -> str:
        """
        Giải mã văn bản
        
        Args:
            text: Văn bản cần giải mã
            
        Returns:
            Văn bản đã giải mã
        """
        text = text.upper().replace('J', 'I')
        text = ''.join(c for c in text if c.isalpha())
        
        if len(text) % 2 != 0:
            text += 'X'
        
        result = ''
        for i in range(0, len(text), 2):
            char1 = text[i]
            char2 = text[i + 1]
            decrypted = self._decrypt_pair(char1, char2)
            result += decrypted[0] + decrypted[1]
        
        # Xóa 'X' thừa ở cuối
        while result.endswith('X'):
            result = result[:-1]
        
        return result