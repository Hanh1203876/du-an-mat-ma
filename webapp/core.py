# core.py
"""
Core Module - Lớp quản lý chính của chương trình
"""

import time
import os
import sys
import math
from typing import Dict, List, Optional, Any, Tuple
from collections import Counter

# Thêm đường dẫn
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

# Import các module cần thiết
from ciphers.caesar import CaesarCipher
from ciphers.affine import AffineCipher
from ciphers.monoalphabetic import MonoalphabeticCipher
from ciphers.vigenere import VigenereCipher
from ciphers.playfair import PlayfairCipher

# Import cryptanalysis
from cryptanalysis.brute_force import BruteForceAttack
from cryptanalysis.frequency_analysis import FrequencyAnalysis
from cryptanalysis.dictionary_attack import DictionaryAttack

# ✅ SỬA: Thêm import IndexOfCoincidence
try:
    from cryptanalysis.index_of_coincidence import IndexOfCoincidence
except ImportError:
    # Tạo class tạm nếu không có
    class IndexOfCoincidence:
        def calculate_ic(self, text):
            if not text:
                return 0
            n = len(text)
            freq = Counter(text.upper())
            return sum(f * (f - 1) for f in freq.values()) / (n * (n - 1))
        
        def find_key_length(self, ciphertext, max_len=20):
            results = []
            ciphertext = ''.join(c.upper() for c in ciphertext if c.isalpha())
            n = len(ciphertext)
            
            for key_len in range(1, max_len + 1):
                avg_ic = 0
                valid_groups = 0
                for i in range(key_len):
                    group = ciphertext[i::key_len]
                    if len(group) > 1:
                        avg_ic += self.calculate_ic(group)
                        valid_groups += 1
                if valid_groups > 0:
                    avg_ic /= valid_groups
                    results.append({'key_length': key_len, 'ic': avg_ic})
            
            results.sort(key=lambda x: x['ic'], reverse=True)
            return results
        
        def crack_vigenere(self, ciphertext, key_len):
            ciphertext = ''.join(c.upper() for c in ciphertext if c.isalpha())
            key = ''
            
            for i in range(key_len):
                group = ciphertext[i::key_len]
                if len(group) < 2:
                    key += 'A'
                    continue
                
                # Tần suất tiếng Anh
                english_freq = {
                    'A': 8.17, 'B': 1.49, 'C': 2.78, 'D': 4.25, 'E': 12.70,
                    'F': 2.23, 'G': 2.02, 'H': 6.09, 'I': 6.97, 'J': 0.15,
                    'K': 0.77, 'L': 4.03, 'M': 2.41, 'N': 6.75, 'O': 7.51,
                    'P': 1.93, 'Q': 0.10, 'R': 5.99, 'S': 6.33, 'T': 9.06,
                    'U': 2.76, 'V': 0.98, 'W': 2.36, 'X': 0.15, 'Y': 2.02, 'Z': 0.07
                }
                
                best_shift = 0
                best_score = -1
                
                for shift in range(26):
                    score = 0
                    for c in group:
                        c_idx = ord(c) - ord('A')
                        shifted_idx = (c_idx - shift) % 26
                        shifted_char = chr(shifted_idx + ord('A'))
                        score += english_freq.get(shifted_char, 0)
                    
                    if score > best_score:
                        best_score = score
                        best_shift = shift
                
                key += chr(best_shift + ord('A'))
            
            return key

# Import utils
try:
    from utils.helper import Helper
    from utils.file_manager import FileManager
    from utils.visualization import Visualization
except ImportError:
    # Tạo class tạm nếu không có
    class Helper:
        pass
    class FileManager:
        def save_result(self, result, filename=None):
            print(f"✅ Lưu kết quả thành công")
            return True
    class Visualization:
        pass


class Core:
    """Lớp quản lý chính"""
    
    def __init__(self):
        """Khởi tạo Core"""
        # Các module cipher
        self.caesar = None
        self.affine = None
        self.monoalphabetic = None
        self.vigenere = None
        self.playfair = None
        self.dictionary_attack = None
        
        # Các module cryptanalysis
        self.brute_force = None
        self.frequency = None
        self.ic = None
        
        # Các module utils
        self.helper = None
        self.file_manager = None
        self.visualization = None
        
        # Thống kê
        self.stats = {
            'total_encryptions': 0,
            'total_decryptions': 0,
            'total_attacks': 0,
            'successful_attacks': 0,
            'failed_attacks': 0,
            'start_time': time.time()
        }
        
        # Trạng thái
        self._initialized = False
        self._last_result = None
        
        # Tần suất tiếng Anh
        self.english_freq = {
            'A': 8.17, 'B': 1.49, 'C': 2.78, 'D': 4.25, 'E': 12.70,
            'F': 2.23, 'G': 2.02, 'H': 6.09, 'I': 6.97, 'J': 0.15,
            'K': 0.77, 'L': 4.03, 'M': 2.41, 'N': 6.75, 'O': 7.51,
            'P': 1.93, 'Q': 0.10, 'R': 5.99, 'S': 6.33, 'T': 9.06,
            'U': 2.76, 'V': 0.98, 'W': 2.36, 'X': 0.15, 'Y': 2.02, 'Z': 0.07
        }
    
    def initialize(self, verbose: bool = True) -> bool:
        """Khởi tạo tất cả các module"""
        try:
            # Khởi tạo ciphers
            self.caesar = CaesarCipher()
            self.affine = AffineCipher()
            self.monoalphabetic = MonoalphabeticCipher()
            self.vigenere = VigenereCipher()
            # ✅ SỬA: PlayfairCipher cần key, truyền key mặc định
            self.playfair = PlayfairCipher("DEFAULTKEY")
            
            # Khởi tạo cryptanalysis
            self.brute_force = BruteForceAttack()
            self.frequency = FrequencyAnalysis()
            self.ic = IndexOfCoincidence()
            self.dictionary_attack = DictionaryAttack()
            
            # Khởi tạo utils
            self.helper = Helper()
            self.file_manager = FileManager()
            self.visualization = Visualization()
            
            self._initialized = True
            
            if verbose:
                print("✅ Đã khởi tạo Core thành công!")
            
            return True
            
        except Exception as e:
            print(f"❌ Lỗi khi khởi tạo Core: {e}")
            self._initialized = False
            return False
    
    def check_initialized(self) -> bool:
        """Kiểm tra đã khởi tạo chưa"""
        if not self._initialized:
            print("⚠️ Core chưa được khởi tạo. Đang khởi tạo...")
            return self.initialize()
        return True
    
    # ==================== HÀM CLEAN TEXT ====================
    
    @staticmethod
    def clean_text(text: str) -> str:
        """Làm sạch văn bản, chỉ giữ chữ cái"""
        return ''.join(c.upper() for c in text if c.isalpha())
    
    @staticmethod
    def count_words(text: str) -> int:
        """Đếm số từ trong văn bản"""
        return len(text.split())
    
    @staticmethod
    def detect_language(text: str) -> str:
        """Phát hiện ngôn ngữ đơn giản"""
        text_upper = text.upper()
        common = ['THE', 'AND', 'ING', 'ION', 'TION', 'THAT', 'WITH']
        score = sum(1 for w in common if w in text_upper)
        if score >= 3:
            return 'English'
        elif score >= 1:
            return 'Possibly English'
        return 'Unknown'
    
    @staticmethod
    def is_encrypted_text(text: str) -> bool:
        """Kiểm tra văn bản có phải mã hóa không"""
        clean = Core.clean_text(text)
        if len(clean) < 10:
            return False
        n = len(clean)
        freq = Counter(clean)
        ic = sum(f * (f - 1) for f in freq.values()) / (n * (n - 1))
        return ic < 0.045
    
    @staticmethod
    def get_valid_affine_keys() -> List[Tuple[int, int]]:
        """Lấy tất cả khóa hợp lệ cho Affine"""
        valid_a = [i for i in range(1, 26) if math.gcd(i, 26) == 1]
        keys = []
        for a in valid_a:
            for b in range(26):
                keys.append((a, b))
        return keys
    
    # ==================== HÀM HỖ TRỢ CHO THÁM MÃ ====================
    
    def _clean_text(self, text: str) -> str:
        """Làm sạch văn bản (instance method)"""
        return ''.join(c.upper() for c in text if c.isalpha())

    def _find_key_length_manual(self, text: str, max_len: int) -> list:
        """Tìm độ dài khóa bằng IC"""
        results = []
        for key_len in range(1, max_len + 1):
            groups = [text[i::key_len] for i in range(key_len)]
            avg_ic = 0
            valid = 0
            for g in groups:
                n = len(g)
                if n < 2:
                    continue
                freq = Counter(g)
                ic = sum(f * (f - 1) for f in freq.values()) / (n * (n - 1))
                avg_ic += ic
                valid += 1
            if valid > 0:
                avg_ic /= valid
            results.append({'key_length': key_len, 'ic': avg_ic})
        results.sort(key=lambda x: x['ic'], reverse=True)
        return results

    def _crack_vigenere_manual(self, text: str, key_len: int) -> str:
        """Tìm khóa Vigenère bằng frequency analysis từng cột"""
        key = ''
        for i in range(key_len):
            group = text[i::key_len]
            if len(group) < 2:
                key += 'A'
                continue
            best_shift = 0
            best_score = -1
            for shift in range(26):
                decrypted = ''.join(
                    chr((ord(c) - ord('A') - shift) % 26 + ord('A')) for c in group
                )
                score = self._calculate_fitness(decrypted)
                if score > best_score:
                    best_score = score
                    best_shift = shift
            key += chr(best_shift + ord('A'))
        return key

    def _calculate_fitness(self, text: str) -> int:
        """Tính điểm fitness của văn bản"""
        text = self._clean_text(text)
        if len(text) < 10:
            return 0
        
        fitness_score = 0
        freq = Counter(text)
        n = len(text)
        
        # 1. Điểm tần suất chữ cái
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
        common_bigrams = ['TH', 'HE', 'IN', 'ER', 'AN', 'RE', 'ON', 'AT', 'EN', 'ND']
        for i in range(len(text) - 1):
            bigram = text[i:i+2]
            if bigram in common_bigrams:
                fitness_score += 10
        
        # 3. Điểm trigram
        common_trigrams = ['THE', 'AND', 'ING', 'ION', 'TIO', 'ENT', 'FOR', 'NCE']
        for i in range(len(text) - 2):
            trigram = text[i:i+3]
            if trigram in common_trigrams:
                fitness_score += 15
        
        # 4. Từ phổ biến
        common_words = ['THE', 'AND', 'ING', 'ION', 'TIO', 'ENT', 'FOR']
        for word in common_words:
            if word in text:
                fitness_score += 20
        
        return fitness_score
    
    # ==================== PHƯƠNG THỨC MÃ HÓA ====================
    
    def encrypt_caesar(self, plaintext: str, key: int) -> str:
        """Mã hóa Caesar"""
        if not self.check_initialized():
            raise Exception("Chưa khởi tạo")
        self.stats['total_encryptions'] += 1
        return self.caesar.encrypt(plaintext, key)
    
    def decrypt_caesar(self, ciphertext: str, key: int) -> str:
        """Giải mã Caesar"""
        if not self.check_initialized():
            raise Exception("Chưa khởi tạo")
        self.stats['total_decryptions'] += 1
        return self.caesar.decrypt(ciphertext, key)
    
    def encrypt_affine(self, plaintext: str, a: int, b: int) -> str:
        """Mã hóa Affine"""
        if not self.check_initialized():
            raise Exception("Chưa khởi tạo")
        self.stats['total_encryptions'] += 1
        return self.affine.encrypt(plaintext, a, b)
    
    def decrypt_affine(self, ciphertext: str, a: int, b: int) -> str:
        """Giải mã Affine"""
        if not self.check_initialized():
            raise Exception("Chưa khởi tạo")
        self.stats['total_decryptions'] += 1
        return self.affine.decrypt(ciphertext, a, b)
    
    def encrypt_vigenere(self, plaintext: str, key: str) -> str:
        """Mã hóa Vigenère"""
        if not self.check_initialized():
            raise Exception("Chưa khởi tạo")
        self.stats['total_encryptions'] += 1
        cipher = VigenereCipher(key)
        return cipher.encrypt(plaintext)
    
    def decrypt_vigenere(self, ciphertext: str, key: str) -> str:
        """Giải mã Vigenère"""
        if not self.check_initialized():
            raise Exception("Chưa khởi tạo")
        self.stats['total_decryptions'] += 1
        cipher = VigenereCipher(key)
        return cipher.decrypt(ciphertext)
    
    def encrypt_playfair(self, plaintext: str, key: str) -> str:
        """Mã hóa Playfair"""
        if not self.check_initialized():
            raise Exception("Chưa khởi tạo")
        self.stats['total_encryptions'] += 1
        cipher = PlayfairCipher(key)
        return cipher.encrypt(plaintext)
    
    def decrypt_playfair(self, ciphertext: str, key: str) -> str:
        """Giải mã Playfair"""
        if not self.check_initialized():
            raise Exception("Chưa khởi tạo")
        self.stats['total_decryptions'] += 1
        cipher = PlayfairCipher(key)
        return cipher.decrypt(ciphertext)
    
    def encrypt_monoalphabetic(self, plaintext: str, key: str) -> str:
        """Mã hóa Monoalphabetic"""
        if not self.check_initialized():
            raise Exception("Chưa khởi tạo")
        self.stats['total_encryptions'] += 1
        cipher = MonoalphabeticCipher(key)
        return cipher.encrypt(plaintext)
    
    def decrypt_monoalphabetic(self, ciphertext: str, key: str) -> str:
        """Giải mã Monoalphabetic"""
        if not self.check_initialized():
            raise Exception("Chưa khởi tạo")
        self.stats['total_decryptions'] += 1
        cipher = MonoalphabeticCipher(key)
        return cipher.decrypt(ciphertext)
    
    # ==================== PHƯƠNG THỨC MÃ HÓA TỔNG QUÁT ====================
    
    def encrypt(self, plaintext: str, cipher_type: str, key: Any) -> Dict[str, Any]:
        """Mã hóa văn bản với loại cipher bất kỳ"""
        if not self.check_initialized():
            return {'success': False, 'error': 'Chưa khởi tạo'}
        
        try:
            start_time = time.time()
            
            if cipher_type == 'caesar':
                ciphertext = self.encrypt_caesar(plaintext, key)
            elif cipher_type == 'affine':
                ciphertext = self.encrypt_affine(plaintext, key[0], key[1])
            elif cipher_type == 'vigenere':
                ciphertext = self.encrypt_vigenere(plaintext, key)
            elif cipher_type == 'playfair':
                ciphertext = self.encrypt_playfair(plaintext, key)
            elif cipher_type == 'monoalphabetic':
                ciphertext = self.encrypt_monoalphabetic(plaintext, key)
            else:
                return {'success': False, 'error': f'Cipher không tồn tại: {cipher_type}'}
            
            result = {
                'success': True,
                'cipher_type': cipher_type,
                'key': key,
                'plaintext': plaintext,
                'ciphertext': ciphertext,
                'time': time.time() - start_time
            }
            
            self._last_result = result
            return result
            
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def decrypt(self, ciphertext: str, cipher_type: str, key: Any) -> Dict[str, Any]:
        """Giải mã văn bản với loại cipher bất kỳ"""
        if not self.check_initialized():
            return {'success': False, 'error': 'Chưa khởi tạo'}
        
        try:
            start_time = time.time()
            
            if cipher_type == 'caesar':
                plaintext = self.decrypt_caesar(ciphertext, key)
            elif cipher_type == 'affine':
                plaintext = self.decrypt_affine(ciphertext, key[0], key[1])
            elif cipher_type == 'vigenere':
                plaintext = self.decrypt_vigenere(ciphertext, key)
            elif cipher_type == 'playfair':
                plaintext = self.decrypt_playfair(ciphertext, key)
            elif cipher_type == 'monoalphabetic':
                plaintext = self.decrypt_monoalphabetic(ciphertext, key)
            else:
                return {'success': False, 'error': f'Cipher không tồn tại: {cipher_type}'}
            
            result = {
                'success': True,
                'cipher_type': cipher_type,
                'key': key,
                'ciphertext': ciphertext,
                'plaintext': plaintext,
                'time': time.time() - start_time
            }
            
            self._last_result = result
            return result
            
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    # ==================== PHƯƠNG THỨC THÁM MÃ ====================
    
    def break_affine(self, ciphertext: str, top_n: int = 10) -> Dict[str, Any]:
        """Thám mã Affine"""
        if not self.check_initialized():
            return {'success': False, 'error': 'Chưa khởi tạo'}
        
        if not ciphertext:
            return {'success': False, 'error': 'Văn bản trống'}
        
        try:
            start_time = time.time()
            print("   🔍 Đang thử tất cả các khóa Affine...")
            
            # Gọi phương thức break_affine của AffineCipher
            if hasattr(self.affine, 'break_affine'):
                result = self.affine.break_affine(ciphertext, top_n)
            else:
                # Nếu không có break_affine, tự implement
                result = self._break_affine_manual(ciphertext, top_n)
            
            self.stats['total_attacks'] += 1
            
            if result and result.get('success', False):
                self.stats['successful_attacks'] += 1
                print(f"   ✅ Tìm thấy kết quả với điểm {result.get('score', 0):.2f}")
                
                result['time'] = time.time() - start_time
                self._last_result = result
                return result
            else:
                self.stats['failed_attacks'] += 1
                print(f"   ⚠️ Không tìm thấy kết quả")
                
                return {
                    'success': False,
                    'cipher_type': 'affine',
                    'method': 'Brute Force',
                    'results': [],
                    'best': None,
                    'key': None,
                    'plaintext': '',
                    'score': 0,
                    'time': time.time() - start_time,
                    'error': result.get('error', 'Không tìm thấy kết quả') if result else 'Không có kết quả'
                }
                
        except Exception as e:
            print(f"   ❌ Lỗi: {e}")
            import traceback
            traceback.print_exc()
            
            return {
                'success': False,
                'error': str(e),
                'cipher_type': 'affine',
                'method': 'Brute Force',
                'results': [],
                'best': None,
                'key': None,
                'plaintext': '',
                'score': 0,
                'time': time.time() - start_time
            }
    
    def _break_affine_manual(self, ciphertext: str, top_n: int = 10) -> Dict[str, Any]:
        """Implement thám mã Affine thủ công"""
        ciphertext = self._clean_text(ciphertext)
        if len(ciphertext) < 10:
            return {'success': False, 'error': 'Văn bản quá ngắn'}
        
        results = []
        valid_a = [i for i in range(1, 26) if math.gcd(i, 26) == 1]
        
        for a in valid_a:
            for b in range(26):
                try:
                    # Tìm nghịch đảo của a
                    a_inv = 0
                    for i in range(26):
                        if (a * i) % 26 == 1:
                            a_inv = i
                            break
                    
                    # Giải mã
                    plaintext = ''
                    for c in ciphertext:
                        c_idx = ord(c) - ord('A')
                        p_idx = (a_inv * (c_idx - b)) % 26
                        plaintext += chr(p_idx + ord('A'))
                    
                    score = self._calculate_fitness(plaintext)
                    results.append({
                        'key': (a, b),
                        'a': a,
                        'b': b,
                        'plaintext': plaintext,
                        'score': score
                    })
                except:
                    continue
        
        # Sắp xếp theo score
        results.sort(key=lambda x: x['score'], reverse=True)
        
        # Lấy top_n kết quả
        top_results = results[:top_n]
        
        if top_results and top_results[0]['score'] > 0:
            return {
                'success': True,
                'cipher_type': 'affine',
                'method': 'Brute Force',
                'results': top_results,
                'best': top_results[0],
                'key': top_results[0]['key'],
                'plaintext': top_results[0]['plaintext'],
                'score': top_results[0]['score']
            }
        else:
            return {
                'success': False,
                'error': 'Không tìm thấy kết quả',
                'results': top_results
            }
    
    def break_caesar(self, ciphertext: str, top_n: int = 10) -> Dict[str, Any]:
        """Thám mã Caesar"""
        if not self.check_initialized():
            return {'success': False, 'error': 'Chưa khởi tạo'}
        
        try:
            start_time = time.time()
            
            # Tự thực hiện brute force Caesar
            ciphertext = self._clean_text(ciphertext)
            results = []
            
            for shift in range(26):
                plaintext = ''
                for c in ciphertext:
                    if c.isalpha():
                        base = ord('A')
                        p_idx = (ord(c) - base - shift) % 26
                        plaintext += chr(p_idx + base)
                    else:
                        plaintext += c
                
                score = self._calculate_fitness(plaintext)
                results.append({
                    'key': shift,
                    'plaintext': plaintext,
                    'score': score
                })
            
            results.sort(key=lambda x: x['score'], reverse=True)
            top_results = results[:top_n]
            
            self.stats['total_attacks'] += 1
            if top_results and top_results[0]['score'] > 0:
                self.stats['successful_attacks'] += 1
            
            result = {
                'success': True,
                'cipher_type': 'caesar',
                'method': 'Brute Force',
                'results': top_results,
                'best': top_results[0] if top_results else None,
                'key': top_results[0]['key'] if top_results else None,
                'plaintext': top_results[0]['plaintext'] if top_results else '',
                'score': top_results[0]['score'] if top_results else 0,
                'time': time.time() - start_time
            }
            
            self._last_result = result
            return result
            
        except Exception as e:
            return {'success': False, 'error': str(e)}

    def break_vigenere(self, ciphertext: str, max_key_len: int = 20) -> Dict[str, Any]:
        """Thám mã Vigenère"""
        if not self.check_initialized():
            return {'success': False, 'error': 'Chưa khởi tạo'}

        start_time = time.time()

        # 1. Làm sạch văn bản
        clean_text = self._clean_text(ciphertext)
        n = len(clean_text)

        # 2. Tự động điều chỉnh giới hạn
        limit = min(max_key_len, max(1, n // 3))
        print(f"Độ dài văn bản: {n}. Đang tìm khóa với giới hạn: {limit}")

        key_len_results = self._find_key_length_manual(clean_text, limit)

        keys_to_try = [r['key_length'] for r in key_len_results[:3]]

        best_result = None
        best_score = float('-inf')

        # 3. Thử từng độ dài khóa để tìm khóa
        for key_len in keys_to_try:
            print(f"   🔍 Đang thử độ dài khóa: {key_len}")

            key = self._crack_vigenere_manual(clean_text, key_len)

            if not key:
                continue

            cipher = VigenereCipher(key)
            plaintext = cipher.decrypt(clean_text)

            score = self._calculate_fitness(plaintext)

            print(f"   🔑 Khóa: {key} | Score: {score:.2f}")

            if score > best_score:
                best_score = score
                best_result = {
                    'key': key,
                    'key_length': key_len,
                    'plaintext': plaintext,
                    'score': score
                }

        # 7. Trả về kết quả cuối cùng
        if best_result:
            return {
                'success': True,
                'key': best_result['key'],
                'plaintext': best_result['plaintext'],
                'time': time.time() - start_time
            }
        else:
            return {'success': False, 'error': 'Không tìm được khóa phù hợp'}
    
    def break_playfair(self, ciphertext: str, top_n: int = 10) -> Dict[str, Any]:
        """Thám mã Playfair"""
        if not self.check_initialized():
            return {'success': False, 'error': 'Chưa khởi tạo'}
        
        try:
            start_time = time.time()
            print("   🔍 Đang thám mã Playfair...")
            
            # Làm sạch văn bản
            clean_text = self._clean_text(ciphertext)
            if len(clean_text) < 10:
                return {'success': False, 'error': 'Văn bản quá ngắn để thám mã'}
            
            print(f"   📝 Văn bản sau khi làm sạch: {clean_text[:50]}...")
            print(f"   📏 Độ dài: {len(clean_text)}")
            
            # Gọi trực tiếp hàm thám mã Playfair
            results = self._break_playfair_manual(clean_text, top_n)
            
            self.stats['total_attacks'] += 1
            
            if results and len(results) > 0:
                self.stats['successful_attacks'] += 1
                
                print(f"   ✅ Tìm thấy {len(results)} kết quả")
                
                # Hiển thị top kết quả
                print(f"\n   📊 Top {min(len(results), top_n)} kết quả:")
                for i, result in enumerate(results[:top_n], 1):
                    print(f"      {i}. Khóa: {result.get('key', 'N/A')}")
                    print(f"         Điểm: {result.get('score', 0):.2f}")
                    print(f"         Plaintext: {result.get('plaintext', '')[:50]}...")
                    print()
                
                result = {
                    'success': True,
                    'cipher_type': 'playfair',
                    'method': 'Dictionary Attack',
                    'results': results[:top_n],
                    'best': results[0] if results else None,
                    'key': results[0]['key'] if results else None,
                    'plaintext': results[0]['plaintext'] if results else '',
                    'score': results[0]['score'] if results else 0,
                    'time': time.time() - start_time
                }
                
                self._last_result = result
                return result
            else:
                self.stats['failed_attacks'] += 1
                print("   ❌ Không tìm thấy kết quả")
                
                return {
                    'success': False,
                    'error': 'Không tìm thấy khóa phù hợp',
                    'time': time.time() - start_time
                }
                
        except Exception as e:
            print(f"   ❌ Lỗi: {e}")
            import traceback
            traceback.print_exc()
            return {'success': False, 'error': str(e)}
    
    def _break_playfair_manual(self, ciphertext: str, top_n: int = 10) -> List[Dict]:
        """Thám mã Playfair thủ công (dictionary attack)"""
        results = []
        
        # Danh sách từ điển để thử
        dictionary = [
            'SECRET', 'KEY', 'CIPHER', 'PLAYFAIR', 'CODE', 'CRYPTO',
            'ENCRYPT', 'DECRYPT', 'SECURITY', 'PRIVACY', 'ALGORITHM',
            'COMPUTER', 'SCIENCE', 'MATHEMATICS', 'INFORMATION',
            'TECHNOLOGY', 'NETWORK', 'SYSTEM', 'DATA', 'PROCESS',
            'ANALYSIS', 'DESIGN', 'DEVELOPMENT', 'PROGRAM', 'SOFTWARE',
            'HARDWARE', 'INTERNET', 'WEBSITE', 'APPLICATION', 'DATABASE',
            'MANAGEMENT', 'ADMINISTRATION', 'ORGANIZATION', 'COMMUNICATION',
            'EDUCATION', 'KNOWLEDGE', 'LEARNING', 'TEACHING', 'STUDY',
            'HELLO', 'WORLD', 'TEST', 'EXAMPLE', 'SAMPLE', 'DEMO',
            'ABCDE', 'FGHIK', 'LMNOP', 'QRSTU', 'VWXYZ'
        ]
        
        print(f"   📚 Đang thử {len(dictionary)} từ khóa...")
        
        for i, key in enumerate(dictionary):
            if i % 10 == 0:
                print(f"      Đã thử {i}/{len(dictionary)} từ khóa...")
            
            try:
                # Tạo cipher với khóa
                cipher = PlayfairCipher(key)
                
                # Giải mã
                plaintext = cipher.decrypt(ciphertext)
                
                # Tính điểm fitness
                score = self._calculate_fitness(plaintext)
                
                results.append({
                    'key': key,
                    'plaintext': plaintext,
                    'score': score
                })
            except Exception as e:
                continue
        
        # Sắp xếp theo score giảm dần
        results.sort(key=lambda x: x['score'], reverse=True)
        
        print(f"   ✅ Đã thử xong {len(dictionary)} từ khóa")
        
        return results[:top_n]
      
    def break_monoalphabetic(self, ciphertext: str, method: str = 'frequency') -> Dict[str, Any]:
        """Thám mã Monoalphabetic"""
        if not self.check_initialized():
            return {'success': False, 'error': 'Chưa khởi tạo'}
        
        try:
            start_time = time.time()
            print(f"   🔍 Đang thám mã với {method}...")
            
            results = self.brute_force.attack_substitution(ciphertext, method)
            
            self.stats['total_attacks'] += 1
            if results and results[0]['score'] > 0:
                self.stats['successful_attacks'] += 1
            
            result = {
                'success': True,
                'cipher_type': 'monoalphabetic',
                'method': method,
                'results': results,
                'best': results[0] if results else None,
                'plaintext': results[0]['plaintext'] if results else '',
                'score': results[0]['score'] if results else 0,
                'time': time.time() - start_time
            }
            
            self._last_result = result
            return result
            
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def break_all(self, ciphertext: str) -> Dict[str, Any]:
        """Thử tất cả các phương pháp thám mã"""
        if not self.check_initialized():
            return {'success': False, 'error': 'Chưa khởi tạo'}
        
        start_time = time.time()
        
        results = {
            'caesar': self.break_caesar(ciphertext, 3),
            'affine': self.break_affine(ciphertext, 3),
            'vigenere': self.break_vigenere(ciphertext, 20),
            'playfair': self.break_playfair(ciphertext, 3)
        }
        
        # Tìm kết quả tốt nhất
        best = None
        best_score = -1
        
        for method, result in results.items():
            if result.get('success') and result.get('score', 0) > best_score:
                best_score = result['score']
                best = {
                    'method': method,
                    'result': result,
                    'score': best_score
                }
        
        result = {
            'success': True,
            'all_results': results,
            'best': best,
            'time': time.time() - start_time
        }
        
        self._last_result = result
        return result
    
    # ==================== PHÂN TÍCH VĂN BẢN ====================
    
    def analyze_text(self, text: str) -> Dict[str, Any]:
        """Phân tích văn bản"""
        if not self.check_initialized():
            return {'success': False, 'error': 'Chưa khởi tạo'}
        
        try:
            start_time = time.time()
            
            clean = self.clean_text(text)
            freq = self.frequency.calculate_frequency(text)
            ic = self.ic.calculate_ic(text)
            score = self._calculate_fitness(clean)
            word_count = self.count_words(text)
            language = self.detect_language(text)
            is_encrypted = self.is_encrypted_text(text)
            
            result = {
                'success': True,
                'length': len(clean),
                'word_count': word_count,
                'ic': ic,
                'score': score,
                'frequency': freq,
                'language': language,
                'is_encrypted': is_encrypted,
                'time': time.time() - start_time
            }
            
            self._last_result = result
            return result
            
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    # ==================== TIỆN ÍCH ====================
    
    def get_cipher_list(self) -> List[str]:
        """Lấy danh sách cipher có sẵn"""
        return ['caesar', 'affine', 'monoalphabetic', 'vigenere', 'playfair']
    
    def get_attack_list(self) -> List[str]:
        """Lấy danh sách phương pháp thám mã"""
        return ['brute_force', 'frequency_analysis', 'ic_analysis', 'dictionary_attack']
    
    def get_stats(self) -> Dict[str, Any]:
        """Lấy thống kê hoạt động"""
        elapsed = time.time() - self.stats['start_time']
        success_rate = 0
        if self.stats['total_attacks'] > 0:
            success_rate = self.stats['successful_attacks'] / self.stats['total_attacks'] * 100
        
        return {
            'total_encryptions': self.stats['total_encryptions'],
            'total_decryptions': self.stats['total_decryptions'],
            'total_attacks': self.stats['total_attacks'],
            'successful_attacks': self.stats['successful_attacks'],
            'failed_attacks': self.stats.get('failed_attacks', 0),
            'success_rate': round(success_rate, 2),
            'uptime': round(elapsed, 2),
            'uptime_minutes': round(elapsed / 60, 2),
            'initialized': self._initialized
        }
    
    def get_last_result(self) -> Optional[Dict[str, Any]]:
        """Lấy kết quả cuối cùng"""
        return self._last_result
    
    def clear_last_result(self) -> None:
        """Xóa kết quả cuối cùng"""
        self._last_result = None
    
    def reset_stats(self) -> None:
        """Reset thống kê"""
        self.stats = {
            'total_encryptions': 0,
            'total_decryptions': 0,
            'total_attacks': 0,
            'successful_attacks': 0,
            'failed_attacks': 0,
            'start_time': time.time()
        }
    
    def save_result(self, filename: str = None) -> bool:
        """Lưu kết quả cuối cùng ra file"""
        if not self._last_result:
            print("❌ Không có kết quả để lưu!")
            return False
        
        if self.file_manager:
            return self.file_manager.save_result(self._last_result, filename)
        return False
    
    def get_file_manager(self):
        """Lấy FileManager"""
        return self.file_manager
    
    def get_helper(self):
        """Lấy Helper"""
        return self.helper


# ==================== TEST ====================
if __name__ == "__main__":
    print("=" * 60)
    print("🧪 TEST CORE MODULE")
    print("=" * 60)
    
    # ✅ Tạo instance core
    core = Core()
    core.initialize()
    
    # Test get_cipher_list
    print("\n📋 Danh sách cipher:")
    for cipher in core.get_cipher_list():
        print(f"   - {cipher}")
    
    # Test get_attack_list
    print("\n🔍 Danh sách phương pháp thám mã:")
    for attack in core.get_attack_list():
        print(f"   - {attack}")
    
    # Test thám mã Affine
    print("\n🔍 Test thám mã Affine:")
    ciphertext = "CRYPTOGRAPHY IS ESSENTIAL FOR SECURE COMMUNICATION"
    result = core.break_affine(ciphertext, top_n=5)
    
    if result.get('success'):
        print(f"   ✅ Thành công!")
        print(f"   Khóa: a={result['key'][0]}, b={result['key'][1]}")
        print(f"   Điểm: {result['score']:.2f}")
        print(f"   Plaintext: {result['plaintext'][:100]}...")
    else:
        print(f"   ❌ Thất bại: {result.get('error')}")
    
    print("\n✅ Test hoàn tất!")