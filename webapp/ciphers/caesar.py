class CaesarCipher:
    """Mật mã Caesar - Thay thế đơn bảng"""
    
    def __init__(self):
        self.alphabet = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
    
    def encrypt(self, plaintext, key):
        """Mã hóa văn bản với khóa k (0-25)"""
        plaintext = plaintext.upper()
        ciphertext = ''
        for char in plaintext:
            if char in self.alphabet:
                idx = (self.alphabet.index(char) + key) % 26
                ciphertext += self.alphabet[idx]
            else:
                ciphertext += char
        return ciphertext
    
    def decrypt(self, ciphertext, key):
        """Giải mã văn bản với khóa k (0-25)"""
        ciphertext = ciphertext.upper()
        plaintext = ''
        for char in ciphertext:
            if char in self.alphabet:
                idx = (self.alphabet.index(char) - key) % 26
                plaintext += self.alphabet[idx]
            else:
                plaintext += char
        return plaintext
    
    def brute_force(self, ciphertext):
        """Thử tất cả 26 khóa và trả về tất cả kết quả"""
        results = []
        for key in range(26):
            decrypted = self.decrypt(ciphertext, key)
            results.append({
                'key': key,
                'text': decrypted,
                'score': self._calculate_score(decrypted)
            })
        return sorted(results, key=lambda x: x['score'], reverse=True)
    
    def _calculate_score(self, text):
        """Tính điểm fitness dựa trên tần suất chữ cái"""
        from collections import Counter
        # Loại bỏ ký tự không phải chữ cái
        text = ''.join(c for c in text if c.isalpha())
        if len(text) < 10:
            return 0
        
        freq = Counter(text)
        # Top 6 chữ cái phổ biến nhất trong tiếng Anh
        english_top6 = 'ETAOINSHRDLCUMWFGYPBVKJXQZ'
        sorted_letters = ''.join([pair[0] for pair in freq.most_common(6)])
        
        score = 0
        for i, c in enumerate(sorted_letters):
            if i < len(english_top6) and c == english_top6[i]:
                score += (6 - i) * 10
        return score