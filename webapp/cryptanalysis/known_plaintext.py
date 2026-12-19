class KnownPlaintextAttack:
    """Tấn công với biết trước plaintext-ciphertext"""
    
    def __init__(self):
        self.alphabet = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
    
    def attack_caesar(self, plaintext, ciphertext):
        """Tìm khóa Caesar từ cặp plaintext-ciphertext"""
        plaintext = ''.join(c.upper() for c in plaintext if c.isalpha())
        ciphertext = ''.join(c.upper() for c in ciphertext if c.isalpha())
        
        if not plaintext or not ciphertext or len(plaintext) != len(ciphertext):
            return None
        
        # Tìm shift từ ký tự đầu tiên
        p = self.alphabet.index(plaintext[0])
        c = self.alphabet.index(ciphertext[0])
        key = (c - p) % 26
        
        # Kiểm tra với các ký tự còn lại
        for i in range(1, len(plaintext)):
            p = self.alphabet.index(plaintext[i])
            c = self.alphabet.index(ciphertext[i])
            if (c - p) % 26 != key:
                return None
        
        return key
    
    def attack_affine(self, plaintext, ciphertext):
        """Tìm khóa Affine từ cặp plaintext-ciphertext"""
        from ..ciphers.affine import AffineCipher
        affine = AffineCipher()
        
        plaintext = ''.join(c.upper() for c in plaintext if c.isalpha())
        ciphertext = ''.join(c.upper() for c in ciphertext if c.isalpha())
        
        if len(plaintext) < 2 or len(ciphertext) < 2:
            return None
        
        # Lấy 2 ký tự đầu tiên
        p1 = self.alphabet.index(plaintext[0])
        p2 = self.alphabet.index(plaintext[1])
        c1 = self.alphabet.index(ciphertext[0])
        c2 = self.alphabet.index(ciphertext[1])
        
        # Giải hệ phương trình:
        # c1 = (a*p1 + b) mod 26
        # c2 = (a*p2 + b) mod 26
        delta_p = (p1 - p2) % 26
        delta_c = (c1 - c2) % 26
        
        # Tìm a = delta_c * delta_p^(-1) mod 26
        a_inv = affine._mod_inverse(delta_p, 26)
        if a_inv is None:
            return None
        
        a = (delta_c * a_inv) % 26
        b = (c1 - a * p1) % 26
        
        if affine._is_valid_key(a, b):
            return (a, b)
        return None
    
    def attack_vigenere(self, plaintext, ciphertext, max_key_len=None):
        """Tìm khóa Vigenère từ cặp plaintext-ciphertext"""
        plaintext = ''.join(c.upper() for c in plaintext if c.isalpha())
        ciphertext = ''.join(c.upper() for c in ciphertext if c.isalpha())
        
        if not plaintext or not ciphertext:
            return None
        
        # Lấy độ dài tối đa có thể so sánh
        length = min(len(plaintext), len(ciphertext))
        plaintext = plaintext[:length]
        ciphertext = ciphertext[:length]
        
        # Nếu max_key_len không được cung cấp, ước lượng từ IC
        if max_key_len is None:
            from .index_of_coincidence import IndexOfCoincidence
            ic = IndexOfCoincidence()
            max_key_len = ic.find_key_length(ciphertext, 20)
            if max_key_len == 0:
                max_key_len = 10
        
        # Thử các độ dài khóa
        best_key = None
        best_score = -1
        
        for key_len in range(1, min(max_key_len + 1, length + 1)):
            # Tìm key cho từng vị trí
            key = ''
            valid_key = True
            
            for i in range(key_len):
                # Lấy các ký tự tại vị trí i
                p_chars = [plaintext[j] for j in range(i, length, key_len)]
                c_chars = [ciphertext[j] for j in range(i, length, key_len)]
                
                if not p_chars or not c_chars:
                    valid_key = False
                    break
                
                # Tìm shift từ ký tự đầu tiên
                p = self.alphabet.index(p_chars[0])
                c = self.alphabet.index(c_chars[0])
                shift = (c - p) % 26
                
                # Kiểm tra các ký tự còn lại
                for j in range(1, min(len(p_chars), len(c_chars))):
                    p = self.alphabet.index(p_chars[j])
                    c = self.alphabet.index(c_chars[j])
                    if (c - p) % 26 != shift:
                        valid_key = False
                        break
                
                if valid_key:
                    key += chr(65 + shift)
                else:
                    valid_key = False
                    break
            
            if valid_key and key:
                # Đánh giá khóa
                from ..ciphers.vigenere import VigenereCipher
                vigenere = VigenereCipher()
                decrypted = vigenere.decrypt(ciphertext, key)
                
                # Tính điểm
                from .frequency_analysis import FrequencyAnalysis
                fa = FrequencyAnalysis()
                score = fa.frequency_score(decrypted)
                
                if score > best_score:
                    best_score = score
                    best_key = key
        
        return best_key
    
    def attack_playfair(self, plaintext, ciphertext, common_keys=None):
        """Tìm khóa Playfair từ cặp plaintext-ciphertext"""
        from ..ciphers.playfair import PlayfairCipher
        playfair = PlayfairCipher()
        
        plaintext = ''.join(c.upper().replace('J', 'I') for c in plaintext if c.isalpha())
        ciphertext = ''.join(c.upper().replace('J', 'I') for c in ciphertext if c.isalpha())
        
        if not plaintext or not ciphertext or len(plaintext) != len(ciphertext):
            return None
        
        # Nếu có danh sách khóa phổ biến, thử từng khóa
        if common_keys:
            for key in common_keys:
                try:
                    decrypted = playfair.decrypt(ciphertext, key)
                    # So sánh với plaintext đã biết
                    if decrypted.startswith(plaintext[:10]):
                        return key
                except:
                    continue
        
        # Nếu không, thử tìm khóa dựa trên cặp plaintext-ciphertext
        # Lưu ý: Đây là phiên bản đơn giản, không phải lúc nào cũng tìm được khóa
        # do Playfair có nhiều khóa có thể cho cùng kết quả
        
        # Tạo ma trận từ plaintext và ciphertext
        matrix = self._derive_playfair_matrix(plaintext, ciphertext)
        if matrix:
            return matrix
        
        return None
    
    def _derive_playfair_matrix(self, plaintext, ciphertext):
        """Thử suy luận ma trận Playfair từ cặp plaintext-ciphertext"""
        # Đây là phiên bản đơn giản, chưa đầy đủ
        # Trong thực tế, việc tìm khóa Playfair từ known plaintext rất phức tạp
        
        # Chia thành các cặp
        pairs = []
        for i in range(0, min(len(plaintext), len(ciphertext)), 2):
            if i + 1 < len(plaintext) and i + 1 < len(ciphertext):
                pairs.append((plaintext[i:i+2], ciphertext[i:i+2]))
        
        if not pairs:
            return None
        
        # Suy luận các quy tắc từ cặp
        # Đây là đoạn code đơn giản để minh họa
        # Cần phải giải hệ phương trình từ ma trận 5x5 để tìm khóa chính xác
        
        # Trả về None vì việc tìm khóa Playfair từ known plaintext rất phức tạp
        # và không phải lúc nào cũng thực hiện được
        return None
    
    def frequency_based_attack(self, ciphertext):
        """Tấn công dựa trên tần suất cho mật mã thay thế"""
        from .frequency_analysis import FrequencyAnalysis
        from ..ciphers.monoalphabetic import MonoalphabeticCipher
        
        fa = FrequencyAnalysis()
        mono = MonoalphabeticCipher()
        
        # Phân tích tần suất
        result = mono.frequency_analysis_attack(ciphertext)
        return result