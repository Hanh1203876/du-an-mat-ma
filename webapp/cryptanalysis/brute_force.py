# cryptanalysis/brute_force.py
"""
Brute Force Attack - Tấn công vét cạn
"""

import os
import sys
import math
import random
import itertools
from typing import List, Dict, Optional, Tuple, Any
from collections import Counter

# Thêm đường dẫn
current_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

from ciphers.caesar import CaesarCipher
from ciphers.affine import AffineCipher
from ciphers.vigenere import VigenereCipher
from ciphers.playfair import PlayfairCipher
from cryptanalysis.frequency_analysis import FrequencyAnalysis
from cryptanalysis.index_of_coincidence import IndexOfCoincidence


class BruteForceAttack:
    """Tấn công vét cạn cho các mật mã"""
    
    def __init__(self):
        self.alphabet = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
        self.caesar_cipher = CaesarCipher()
        self.frequency = FrequencyAnalysis()
        self.ic = IndexOfCoincidence()
        
        self.common_bigrams = [
            'TH', 'HE', 'IN', 'ER', 'AN', 'RE', 'ON', 'AT', 'EN', 'ND',
            'ST', 'OR', 'ES', 'TI', 'OF', 'IT', 'ED', 'IS', 'OU', 'TE'
        ]
        
        self.common_trigrams = [
            'THE', 'AND', 'ING', 'ION', 'TIO', 'ENT', 'FOR', 'NCE',
            'TIS', 'RES', 'ERS', 'ITH', 'HIS', 'THA', 'TER'
        ]
        
        self.english_freq_order = 'ETAOINSHRDLCUMWFGYPBVKJXQZ'
        
         # Tần suất tiếng Anh
        self.english_freq = {
            'E': 12.70, 'T': 9.06, 'A': 8.17, 'O': 7.51, 'I': 6.97,
            'N': 6.75, 'S': 6.33, 'H': 6.09, 'R': 5.99, 'D': 4.25,
            'L': 4.03, 'C': 2.78, 'U': 2.76, 'M': 2.41, 'W': 2.36,
            'F': 2.23, 'G': 2.02, 'Y': 2.02, 'P': 1.93, 'B': 1.29,
            'V': 0.98, 'K': 0.77, 'J': 0.15, 'X': 0.15, 'Q': 0.10, 'Z': 0.07
        }
    def mod_inverse(self, a, m):
        """Tìm nghịch đảo của a mod m"""
        a = a % m
        for x in range(1, m):
            if (a * x) % m == 1:
                return x
        return None  # Không tìm thấy

    def decrypt_affine(self, ciphertext, a, b):
        """Giải mã Affine: P = a_inv * (C - b) mod 26"""
        # Tìm nghịch đảo
        a_inv = self.mod_inverse(a, 26)
        if a_inv is None:
            print(f"⚠️ Không tìm thấy nghịch đảo cho a={a}")
            return ""
        
        result = []
        for char in ciphertext.upper():
            if 'A' <= char <= 'Z':
                # Chuyển đổi
                c = ord(char) - ord('A')
                # Giải mã
                p = (a_inv * (c - b)) % 26
                result.append(chr(p + ord('A')))
            else:
                # Giữ nguyên ký tự không phải chữ cái
                result.append(char)
        
        return ''.join(result)
    
    def score_text(self, text):
        """Đánh giá văn bản dựa trên tần suất chữ cái"""
        if not text:
            return 0
        return self._calculate_fitness(text)
    
    def _clean_text(self, text: str) -> str:
        """Làm sạch văn bản"""
        return ''.join(c.upper() for c in text if c.isalpha())
    
    def _calculate_fitness(self, text: str) -> int:
        """Tính điểm fitness của văn bản"""
        text = self._clean_text(text)
        if len(text) < 5:
            return 0
        
        fitness_score = 0
        
        # 1. Điểm tần suất chữ cái
        freq = Counter(text)
        n = len(text)
        
        for char, expected in self.english_freq.items():
            actual = (freq.get(char, 0) / n) * 100
            diff = abs(actual - expected)
            if diff < 2:
                fitness_score += 20
            elif diff < 4:
                fitness_score += 10
            elif diff < 6:
                fitness_score += 5
        
        # 2. Điểm bigram
        for i in range(len(text) - 1):
            bigram = text[i:i+2]
            if bigram in self.common_bigrams:
                fitness_score += 10
                if bigram in self.common_bigrams[:5]:
                    fitness_score += 5
        
        # 3. Điểm trigram
        for i in range(len(text) - 2):
            trigram = text[i:i+3]
            if trigram in self.common_trigrams:
                fitness_score += 15
                if trigram in self.common_trigrams[:3]:
                    fitness_score += 10
        
        # 4. Kiểm tra tỷ lệ nguyên âm/phụ âm
        vowels = 'AEIOU'
        vowel_count = sum(1 for c in text if c in vowels)
        consonant_count = len(text) - vowel_count
        
        if consonant_count > 0:
            ratio = vowel_count / consonant_count
            if 0.35 <= ratio <= 0.65:
                fitness_score += 30
            elif 0.25 <= ratio <= 0.75:
                fitness_score += 15
        
        # 5. Từ phổ biến
        common_words = ['THE', 'AND', 'ING', 'ION', 'TIO', 'ENT', 'FOR', 'NCE']
        for word in common_words:
            if word in text:
                fitness_score += 20
        
        return fitness_score
    
    # ==================== ATTACK CAESAR ====================
    
    def attack_caesar(self, ciphertext: str, top_n: int = 10) -> List[Dict]:
        """Tấn công Caesar - thử tất cả 26 khóa"""
        results = []
        for key in range(26):
            plaintext = self.caesar_cipher.decrypt(ciphertext, key)
            score = self._calculate_fitness(plaintext)
            results.append({
                'key': key,
                'plaintext': plaintext,
                'score': score
            })
        
        results.sort(key=lambda x: x['score'], reverse=True)
        return results[:top_n]
    
    # ==================== ATTACK AFFINE ====================
    
    def attack_affine(self, ciphertext: str, top_n: int = 10) -> List[Dict]:
        """Tấn công Affine - thử tất cả khóa hợp lệ"""
        # ✅ SỬA: Khởi tạo results là list rỗng
        results = []
        valid_a = [1, 3, 5, 7, 9, 11, 15, 17, 19, 21, 23, 25]
        
        # Làm sạch ciphertext
        clean_text = self._clean_text(ciphertext)
        if len(clean_text) < 5:
            print("   ⚠️ Văn bản quá ngắn hoặc không có chữ cái!")
            return []
        
        print(f"   🔍 Đang thử {len(valid_a) * 26} khóa Affine...")
        print(f"   📝 Văn bản: {clean_text[:50]}...")
        
        total_tested = 0
        found_positive = 0
        
        for a in valid_a:
            for b in range(26):
                try:
                    cipher = AffineCipher()
                    plaintext = cipher.decrypt(ciphertext, a, b)
                    score = self._calculate_fitness(plaintext)
                    
                    results.append({
                        'key': (a, b),
                        'plaintext': plaintext,
                        'score': score
                    })
                    total_tested += 1
                    
                    if score > 0:
                        found_positive += 1
                        
                except Exception as e:
                    print(f"Lỗi với khóa ({a},{b}): {e}")
                    continue
        
        print(f"   ✅ Đã thử {total_tested} khóa")
        print(f"   📊 Có {found_positive} kết quả có điểm > 0")
        
        # ✅ SỬA: Sắp xếp theo điểm
        results.sort(key=lambda x: x['score'], reverse=True)
        
        # In top 5
        print("\n📊 Top 5 kết quả:")
        for i, r in enumerate(results[:5]):
            print(f"  #{i+1}: a={r['key'][0]}, b={r['key'][1]}, score={r['score']:.2f}")
            print(f"      {r['plaintext'][:50]}...")
        
        print(f"\n✅ Tìm thấy {len(results)} kết quả")
        
        return results[:top_n]
    # ==================== ATTACK VIGENERE ====================
    
    def attack_vigenere(self, ciphertext: str, max_key_len: int = 20, top_n: int = 10) -> List[Dict]:
        """Tấn công Vigenère"""
        best_key_len = self.ic.find_key_length(ciphertext, max_key_len)
        
        if not best_key_len:
            return []
        
        if best_key_len <= 4:
            return self._attack_vigenere_bruteforce(ciphertext, best_key_len, top_n)
        else:
            return self._attack_vigenere_ic(ciphertext, best_key_len, top_n)
    
    def _attack_vigenere_bruteforce(self, ciphertext: str, key_length: int, top_n: int) -> List[Dict]:
        """Tấn công Vigenère bằng brute force"""
        results = []
        
        total_combinations = 26 ** key_length
        if total_combinations > 100000:
            return self._attack_vigenere_ic(ciphertext, key_length, top_n)
        
        letters = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
        
        for key_tuple in itertools.product(letters, repeat=key_length):
            key = ''.join(key_tuple)
            try:
                cipher = VigenereCipher(key)
                plaintext = cipher.decrypt(ciphertext)
                score = self._calculate_fitness(plaintext)
                results.append({
                    'key': key,
                    'plaintext': plaintext,
                    'score': score
                })
            except Exception:
                continue
        
        results.sort(key=lambda x: x['score'], reverse=True)
        return results[:top_n]
    
    def _attack_vigenere_ic(self, ciphertext: str, key_length: int, top_n: int) -> List[Dict]:
        """Tấn công Vigenère bằng IC"""
        ciphertext_clean = self._clean_text(ciphertext)
        groups = [''] * key_length
        
        for i, char in enumerate(ciphertext_clean):
            groups[i % key_length] += char
        
        key = ''
        
        for group in groups:
            if len(group) < 10:
                key += 'A'
                continue
            
            best_shift = 0
            best_score = -1
            
            for shift in range(26):
                decrypted = self._caesar_decrypt(group, shift)
                score = self._calculate_fitness(decrypted)
                if score > best_score:
                    best_score = score
                    best_shift = shift
            
            key += chr(ord('A') + best_shift)
        
        cipher = VigenereCipher(key)
        plaintext = cipher.decrypt(ciphertext)
        score = self._calculate_fitness(plaintext)
        
        results = [{
            'key': key,
            'plaintext': plaintext,
            'score': score
        }]
        
        return results
    
    def _caesar_decrypt(self, text: str, shift: int) -> str:
        """Giải mã Caesar cho một đoạn văn bản"""
        result = ''
        for char in text:
            if char.isalpha():
                idx = (ord(char) - ord('A') - shift) % 26
                result += chr(ord('A') + idx)
            else:
                result += char
        return result
    
    # ==================== ATTACK SUBSTITUTION ====================
    
    def attack_substitution(self, ciphertext: str, method: str = 'simulated_annealing',
                           max_iterations: int = 10000) -> List[Dict]:
        """Tấn công mật mã thay thế đơn bảng"""
        results = []
        
        if method == 'simulated_annealing':
            result = self._simulated_annealing(ciphertext, max_iterations)
            if result:
                results.append(result)
        elif method == 'frequency':
            result = self._frequency_attack(ciphertext)
            if result:
                results.append(result)
        
        return results
    
    def _simulated_annealing(self, ciphertext: str, max_iterations: int) -> Optional[Dict]:
        """Simulated Annealing cho Monoalphabetic"""
        ciphertext_clean = self._clean_text(ciphertext)
        if len(ciphertext_clean) < 20:
            return None
        
        alphabet = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
        current_mapping = list(alphabet)
        random.shuffle(current_mapping)
        current_mapping = {alphabet[i]: current_mapping[i] for i in range(26)}
        
        current_plaintext = self._apply_mapping(ciphertext, current_mapping)
        current_score = self._calculate_fitness(current_plaintext)
        
        best_mapping = current_mapping.copy()
        best_score = current_score
        best_plaintext = current_plaintext
        
        temperature = 100.0
        cooling_rate = 0.99
        
        for _ in range(max_iterations):
            new_mapping = current_mapping.copy()
            keys = list(new_mapping.keys())
            i, j = random.sample(range(26), 2)
            key_i, key_j = keys[i], keys[j]
            new_mapping[key_i], new_mapping[key_j] = new_mapping[key_j], new_mapping[key_i]
            
            new_plaintext = self._apply_mapping(ciphertext, new_mapping)
            new_score = self._calculate_fitness(new_plaintext)
            
            if new_score > current_score:
                current_mapping = new_mapping
                current_score = new_score
                current_plaintext = new_plaintext
                
                if new_score > best_score:
                    best_mapping = new_mapping
                    best_score = new_score
                    best_plaintext = new_plaintext
            else:
                delta = new_score - current_score
                probability = math.exp(delta / temperature)
                if random.random() < probability:
                    current_mapping = new_mapping
                    current_score = new_score
                    current_plaintext = new_plaintext
            
            temperature *= cooling_rate
        
        return {
            'plaintext': best_plaintext,
            'score': best_score,
            'mapping': best_mapping,
            'method': 'simulated_annealing'
        }
    
    def _frequency_attack(self, ciphertext: str) -> Optional[Dict]:
        """Tấn công bằng phân tích tần suất"""
        freq = self.frequency.calculate_frequency(ciphertext)
        sorted_letters = sorted(freq.items(), key=lambda x: x[1], reverse=True)
        
        mapping = {}
        for i, (c, _) in enumerate(sorted_letters[:10]):
            if i < len(self.english_freq_order):
                mapping[c] = self.english_freq_order[i]
        
        plaintext = self._apply_mapping(ciphertext, mapping)
        score = self._calculate_fitness(plaintext)
        
        return {
            'plaintext': plaintext,
            'score': score,
            'mapping': mapping,
            'method': 'frequency_analysis'
        }
    
    def _apply_mapping(self, text: str, mapping: Dict[str, str]) -> str:
        """Áp dụng mapping để giải mã"""
        result = []
        for char in text:
            if char.isalpha():
                upper_char = char.upper()
                mapped = mapping.get(upper_char, upper_char)
                if char.islower():
                    mapped = mapped.lower()
                result.append(mapped)
            else:
                result.append(char)
        return ''.join(result)
    
    # ==================== ATTACK PLAYFAIR ====================
    
    def attack_playfair(self, ciphertext: str, top_n: int = 10) -> List[Dict]:
        """Tấn công Playfair bằng từ điển"""
        common_keys = ['MONARCHY', 'SECRET', 'KEYWORD', 'PLAYFAIR', 'CIPHER',
                       'CRYPTO', 'SECURITY', 'ENCRYPTION', 'PRINCE', 'ALICE',
                       'KINGDOM', 'PASSWORD', 'PRIVATE', 'PUBLIC']
        
        results = []
        for key in common_keys:
            try:
                cipher = PlayfairCipher(key)
                plaintext = cipher.decrypt(ciphertext)
                score = self._calculate_fitness(plaintext)
                results.append({
                    'key': key,
                    'plaintext': plaintext,
                    'score': score
                })
            except:
                continue
        
        results.sort(key=lambda x: x['score'], reverse=True)
        return results[:top_n]
    
    # ==================== MULTI ATTACK ====================
    
    def multi_attack(self, ciphertext: str) -> Dict:
        """Tấn công đa phương pháp"""
        results = {
            'caesar': self.attack_caesar(ciphertext, 3),
            'affine': self.attack_affine(ciphertext, 3),
            'vigenere': self.attack_vigenere(ciphertext, 20, 3),
            'playfair': self.attack_playfair(ciphertext, 3)
        }
        
        best_method = None
        best_score = -1
        best_plaintext = None
        
        for method, result_list in results.items():
            if result_list and result_list[0]['score'] > best_score:
                best_score = result_list[0]['score']
                best_method = method
                best_plaintext = result_list[0]['plaintext']
        
        return {
            'all_results': results,
            'best_method': best_method,
            'best_score': best_score,
            'best_plaintext': best_plaintext
        }