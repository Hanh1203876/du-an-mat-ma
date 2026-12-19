class MonoalphabeticCipher:
    """Mật mã thay thế đơn bảng - Sử dụng bảng ánh xạ tùy ý"""
    
    def __init__(self):
        self.alphabet = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
    
    def _create_mapping(self, key):
        """Tạo bảng ánh xạ từ khóa"""
        # Xóa các ký tự trùng lặp
        key = key.upper()
        key = ''.join(c for c in key if c.isalpha())
        
        # Xóa ký tự trùng
        unique_chars = []
        for char in key:
            if char not in unique_chars:
                unique_chars.append(char)
        
        # Thêm các chữ cái còn lại
        for char in self.alphabet:
            if char not in unique_chars:
                unique_chars.append(char)
        
        # Tạo ánh xạ
        mapping = {}
        for i, char in enumerate(self.alphabet):
            mapping[char] = unique_chars[i]
        
        return mapping
    
    def _create_inverse_mapping(self, mapping):
        """Tạo ánh xạ ngược"""
        inverse = {}
        for k, v in mapping.items():
            inverse[v] = k
        return inverse
    
    def encrypt(self, plaintext, key):
        """Mã hóa văn bản với từ khóa"""
        mapping = self._create_mapping(key)
        plaintext = plaintext.upper()
        ciphertext = ''
        
        for char in plaintext:
            if char in self.alphabet:
                ciphertext += mapping.get(char, char)
            else:
                ciphertext += char
        
        return ciphertext
    
    def decrypt(self, ciphertext, key):
        """Giải mã văn bản với từ khóa"""
        mapping = self._create_mapping(key)
        inverse_mapping = self._create_inverse_mapping(mapping)
        
        ciphertext = ciphertext.upper()
        plaintext = ''
        
        for char in ciphertext:
            if char in self.alphabet:
                plaintext += inverse_mapping.get(char, char)
            else:
                plaintext += char
        
        return plaintext
    
    def frequency_analysis_attack(self, ciphertext):
        """Tấn công bằng phân tích tần suất"""
        from collections import Counter
        
        ciphertext = ''.join(c.upper() for c in ciphertext if c.isalpha())
        if len(ciphertext) < 50:
            return None
        
        # Tính tần suất trong văn bản mã hóa
        freq = Counter(ciphertext)
        sorted_cipher = ''.join([pair[0] for pair in freq.most_common()])
        
        # Tần suất tiếng Anh
        english_freq = 'ETAOINSHRDLCUMWFGYPBVKJXQZ'
        
        # Tạo ánh xạ dựa trên tần suất
        mapping = {}
        for i, c in enumerate(sorted_cipher):
            if i < len(english_freq):
                mapping[c] = english_freq[i]
        
        # Giải mã với ánh xạ tìm được
        plaintext = ''
        for char in ciphertext:
            plaintext += mapping.get(char, char)
        
        return {
            'mapping': mapping,
            'plaintext': plaintext,
            'score': self._calculate_score(plaintext)
        }
    
    def _calculate_score(self, text):
        """Tính điểm dựa trên tần suất và bigram"""
        from collections import Counter
        
        text = ''.join(c for c in text.upper() if c.isalpha())
        if len(text) < 10:
            return 0
        
        # Điểm tần suất
        freq = Counter(text)
        english_freq_order = 'ETAOINSHRDLCUMWFGYPBVKJXQZ'
        sorted_letters = ''.join([pair[0] for pair in freq.most_common(6)])
        
        freq_score = 0
        for i, c in enumerate(sorted_letters):
            if i < len(english_freq_order) and c == english_freq_order[i]:
                freq_score += (6 - i) * 10
        
        # Điểm bigram
        common_bigrams = ['TH', 'HE', 'IN', 'ER', 'AN', 'RE', 'ON', 'AT', 'EN', 'ND']
        bigram_score = 0
        for i in range(len(text) - 1):
            bigram = text[i:i+2]
            if bigram in common_bigrams:
                bigram_score += 5
        
        return freq_score + bigram_score
    
    def simulated_annealing_attack(self, ciphertext, max_iterations=10000):
        """Tấn công bằng giải thuật Simulated Annealing"""
        import random
        import math
        
        ciphertext = ''.join(c.upper() for c in ciphertext if c.isalpha())
        if len(ciphertext) < 50:
            return None
        
        # Khởi tạo ánh xạ ngẫu nhiên
        current_mapping = list(self.alphabet)
        random.shuffle(current_mapping)
        current_mapping = {self.alphabet[i]: current_mapping[i] for i in range(26)}
        
        current_text = self._apply_mapping(ciphertext, current_mapping)
        current_score = self._calculate_score(current_text)
        
        best_mapping = current_mapping.copy()
        best_score = current_score
        
        temperature = 100.0
        cooling_rate = 0.995
        
        for iteration in range(max_iterations):
            # Tạo ánh xạ mới bằng cách đổi chỗ 2 chữ cái
            new_mapping = current_mapping.copy()
            i, j = random.sample(range(26), 2)
            char1 = self.alphabet[i]
            char2 = self.alphabet[j]
            new_mapping[char1], new_mapping[char2] = new_mapping[char2], new_mapping[char1]
            
            # Đánh giá ánh xạ mới
            new_text = self._apply_mapping(ciphertext, new_mapping)
            new_score = self._calculate_score(new_text)
            
            # Quyết định chấp nhận ánh xạ mới
            if new_score > current_score:
                current_mapping = new_mapping
                current_score = new_score
                if current_score > best_score:
                    best_mapping = current_mapping.copy()
                    best_score = current_score
            else:
                # Chấp nhận với xác suất
                acceptance_prob = math.exp((new_score - current_score) / temperature)
                if random.random() < acceptance_prob:
                    current_mapping = new_mapping
                    current_score = new_score
            
            # Giảm nhiệt độ
            temperature *= cooling_rate
        
        # Giải mã với ánh xạ tốt nhất
        plaintext = self._apply_mapping(ciphertext, best_mapping)
        
        return {
            'mapping': best_mapping,
            'plaintext': plaintext,
            'score': best_score,
            'iterations': max_iterations
        }
    
    def _apply_mapping(self, text, mapping):
        """Áp dụng ánh xạ để giải mã"""
        plaintext = ''
        for char in text:
            if char in self.alphabet:
                plaintext += mapping.get(char, char)
            else:
                plaintext += char
        return plaintext