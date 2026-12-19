import os
import re
from collections import Counter

class DictionaryAttack:
    """Tấn công từ điển - Dùng cho Playfair và các mật mã khác"""
    
    def __init__(self):
        self.common_keys = [
            # Các từ khóa thường gặp
            'CIPHER', 'SECRET', 'KEY', 'CODE', 'PLAYFAIR',
            'MONARCHY', 'KING', 'QUEEN', 'ROYAL', 'CRYPTO',
            'SECURITY', 'PASSWORD', 'CIPHERKEY', 'ENIGMA', 'BOMBE',
            'TURING', 'SHANNON', 'DIFFIE', 'HELLMAN', 'RSA',
            'AES', 'DES', 'BLOWFISH', 'CAST', 'RC4',
            'HACKER', 'CYBER', 'DATA', 'ENCRYPT', 'DECRYPT',
            'ALGORITHM', 'MATHEMATICS', 'COMPUTER', 'SCIENCE',
            'INFORMATION', 'SECURITY', 'NETWORK', 'PROTOCOL',
            'PYTHON', 'JAVA', 'CIPHER', 'CRYPTOGRAPHY',
            'SECRETKEY', 'PRIVATE', 'PUBLIC', 'SHARED',
            # Các tên
            'ALICE', 'BOB', 'CHARLIE', 'DAVE', 'EVE',
            'FRANK', 'GRACE', 'HEIDI', 'IVAN', 'JUDY',
            'MALLORY', 'OSCAR', 'PEGGY', 'SYBIL', 'TRENT',
            # Các từ thông dụng
            'HELLO', 'WORLD', 'TEST', 'SAMPLE', 'DEMO',
            'ADMIN', 'USER', 'ROOT', 'SYSTEM', 'DEFAULT',
            'WELCOME', 'LOGIN', 'PASS', 'ACCESS', 'GRANT'
        ]
        
        # Các khóa phổ biến cho Playfair
        self.playfair_keys = [
            'PLAYFAIR', 'MONARCHY', 'KEYWORD', 'CIPHER', 'SECRET',
            'ENIGMA', 'BOMBE', 'TURING', 'SHANNON', 'CRYPTO',
            'CODEWORD', 'PASSWORD', 'ALGORITHM', 'COMPUTER', 'SECURITY'
        ]
        
        self.english_words = set()
        self.word_freq = {}
    
    def load_dictionary(self, filepath):
        """Tải từ điển tiếng Anh từ file"""
        try:
            if os.path.exists(filepath):
                with open(filepath, 'r', encoding='utf-8') as f:
                    self.english_words = set(word.strip().upper() for word in f)
                print(f"Đã tải {len(self.english_words)} từ từ điển")
                return True
            else:
                # Nếu không có file, tạo từ điển mặc định
                self._create_default_dictionary()
                return True
        except Exception as e:
            print(f"Lỗi tải từ điển: {e}")
            self._create_default_dictionary()
            return False
    
    def _create_default_dictionary(self):
        """Tạo từ điển mặc định"""
        default_words = [
            'THE', 'BE', 'TO', 'OF', 'AND', 'A', 'IN', 'THAT', 'HAVE', 'I',
            'IT', 'FOR', 'NOT', 'ON', 'WITH', 'HE', 'AS', 'YOU', 'DO', 'AT',
            'THIS', 'BUT', 'HIS', 'BY', 'FROM', 'THEY', 'WE', 'SAY', 'HER', 'SHE',
            'OR', 'AN', 'WILL', 'MY', 'ONE', 'ALL', 'WOULD', 'THERE', 'THEIR', 'WHAT',
            'SO', 'UP', 'OUT', 'IF', 'ABOUT', 'WHO', 'GET', 'WHICH', 'GO', 'ME',
            'SECURITY', 'ENCRYPTION', 'DECRYPTION', 'CIPHER', 'CRYPTOGRAPHY',
            'ALGORITHM', 'COMPUTER', 'SCIENCE', 'MATHEMATICS', 'DATA'
        ]
        self.english_words = set(default_words)
        print(f"Đã tạo từ điển mặc định với {len(self.english_words)} từ")
    
    def load_word_frequencies(self, filepath):
        """Tải tần suất từ từ file"""
        try:
            if os.path.exists(filepath):
                with open(filepath, 'r', encoding='utf-8') as f:
                    for line in f:
                        parts = line.strip().split()
                        if len(parts) >= 2:
                            self.word_freq[parts[0].upper()] = int(parts[1])
                print(f"Đã tải tần suất cho {len(self.word_freq)} từ")
                return True
        except:
            pass
        return False
    
    def score_text(self, text):
        """Đánh giá văn bản dựa trên số từ tiếng Anh"""
        text = ''.join(c.upper() for c in text if c.isalpha() or c.isspace())
        if len(text) < 10:
            return 0
        
        # Tách từ
        words = re.findall(r'[A-Z]+', text)
        if not words:
            return 0
        
        score = 0
        valid_words = 0
        
        for word in words:
            # Kiểm tra từ có trong từ điển
            if word in self.english_words:
                valid_words += 1
                # Thưởng dựa trên độ dài từ
                score += len(word) * 2
                # Thưởng dựa trên tần suất
                if word in self.word_freq:
                    score += min(self.word_freq[word] // 100, 10)
            elif len(word) > 3 and self._is_english_like(word):
                # Từ không có trong từ điển nhưng có dạng giống tiếng Anh
                score += 1
        
        # Tỷ lệ từ hợp lệ
        valid_ratio = valid_words / len(words) if words else 0
        score += valid_ratio * 50
        
        return score
    
    def _is_english_like(self, word):
        """Kiểm tra từ có dạng giống tiếng Anh không"""
        if len(word) < 2:
            return False
        
        # Kiểm tra tỷ lệ nguyên âm/phụ âm
        vowels = 'AEIOUY'
        vowel_count = sum(1 for c in word if c in vowels)
        consonant_count = len(word) - vowel_count
        
        if vowel_count == 0:
            return False
        
        ratio = consonant_count / (vowel_count + 1)
        
        # Tiếng Anh thường có tỷ lệ này trong khoảng 0.5 - 3.0
        return 0.5 < ratio < 3.0
    
    def attack_playfair(self, ciphertext, top_n=10):
        """Tấn công Playfair bằng từ điển"""
        from ..ciphers.playfair import PlayfairCipher
        playfair = PlayfairCipher()
        
        results = []
        for key in self.playfair_keys:
            try:
                decrypted = playfair.decrypt(ciphertext, key)
                score = self.score_text(decrypted)
                results.append({
                    'key': key,
                    'plaintext': decrypted,
                    'score': score
                })
            except Exception as e:
                continue
        
        return sorted(results, key=lambda x: x['score'], reverse=True)[:top_n]
    
    def attack_general(self, ciphertext, cipher_type='playfair', top_n=10):
        """Tấn công từ điển tổng quát"""
        if cipher_type.lower() == 'playfair':
            return self.attack_playfair(ciphertext, top_n)
        else:
            # Cho các loại mật mã khác
            from ..ciphers.caesar import CaesarCipher
            from ..ciphers.affine import AffineCipher
            from ..ciphers.vigenere import VigenereCipher
            
            results = []
            for key in self.common_keys:
                try:
                    if cipher_type.lower() == 'caesar':
                        cipher = CaesarCipher()
                        # Thử tất cả các shift
                        for shift in range(26):
                            decrypted = cipher.decrypt(ciphertext, shift)
                            score = self.score_text(decrypted)
                            results.append({
                                'key': shift,
                                'plaintext': decrypted,
                                'score': score
                            })
                    elif cipher_type.lower() == 'affine':
                        cipher = AffineCipher()
                        # Thử tất cả các khóa hợp lệ
                        valid_a = [1, 3, 5, 7, 9, 11, 15, 17, 19, 21, 23, 25]
                        for a in valid_a:
                            for b in range(26):
                                try:
                                    decrypted = cipher.decrypt(ciphertext, a, b)
                                    score = self.score_text(decrypted)
                                    results.append({
                                        'key': (a, b),
                                        'plaintext': decrypted,
                                        'score': score
                                    })
                                except:
                                    continue
                    elif cipher_type.lower() == 'vigenere':
                        cipher = VigenereCipher()
                        decrypted = cipher.decrypt(ciphertext, key)
                        score = self.score_text(decrypted)
                        results.append({
                            'key': key,
                            'plaintext': decrypted,
                            'score': score
                        })
                except:
                    continue
            
            return sorted(results, key=lambda x: x['score'], reverse=True)[:top_n]
    
    def find_key_similarity(self, key1, key2):
        """Tính độ tương đồng giữa 2 khóa"""
        if not key1 or not key2:
            return 0
        
        key1 = key1.upper()
        key2 = key2.upper()
        
        # Tìm độ dài chung
        min_len = min(len(key1), len(key2))
        matches = sum(1 for i in range(min_len) if key1[i] == key2[i])
        
        return matches / max(len(key1), len(key2))
    
    def suggest_keys(self, ciphertext, cipher_type='playfair', top_n=5):
        """Gợi ý khóa dựa trên phân tích"""
        results = self.attack_general(ciphertext, cipher_type, top_n * 2)
        
        # Nhóm các khóa tương tự
        grouped = []
        used = set()
        
        for i, result in enumerate(results):
            if result['key'] in used:
                continue
            
            group = [result]
            used.add(result['key'])
            
            for j in range(i + 1, len(results)):
                if results[j]['key'] in used:
                    continue
                
                similarity = self.find_key_similarity(str(result['key']), str(results[j]['key']))
                if similarity > 0.7:
                    group.append(results[j])
                    used.add(results[j]['key'])
            
            # Tính điểm trung bình của nhóm
            avg_score = sum(r['score'] for r in group) / len(group)
            grouped.append({
                'keys': [r['key'] for r in group],
                'avg_score': avg_score,
                'best': group[0]
            })
        
        return sorted(grouped, key=lambda x: x['avg_score'], reverse=True)[:top_n]
    
    def print_dictionary_stats(self):
        """In thống kê từ điển"""
        print("\n=== Thống kê từ điển ===")
        print(f"Tổng số từ: {len(self.english_words)}")
        print(f"Số từ có tần suất: {len(self.word_freq)}")
        
        if self.english_words:
            lengths = [len(word) for word in self.english_words]
            print(f"Độ dài từ trung bình: {sum(lengths) / len(lengths):.2f}")
            print(f"Từ ngắn nhất: {min(lengths)} ký tự")
            print(f"Từ dài nhất: {max(lengths)} ký tự")
        
        print(f"\n10 khóa phổ biến nhất:")
        for i, key in enumerate(self.common_keys[:10], 1):
            print(f"  {i}. {key}")