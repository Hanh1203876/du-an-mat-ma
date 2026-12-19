# ciphers/affine.py
import math
from typing import List, Dict, Any, Tuple

class AffineCipher:
    def __init__(self):
        self.alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
        self.mod = 26
        self.valid_a = [1, 3, 5, 7, 9, 11, 15, 17, 19, 21, 23, 25]
    
    def gcd(self, a: int, b: int) -> int:
        return math.gcd(a, b)
    
    def mod_inverse(self, a: int, m: int = 26) -> int:
        a = a % m
        for i in range(1, m):
            if (a * i) % m == 1:
                return i
        return -1
    
    def is_valid_key(self, a: int) -> bool:
        return self.gcd(a, self.mod) == 1
    
    def encrypt(self, plaintext: str, a: int, b: int) -> str:
        if not self.is_valid_key(a):
            raise ValueError(f"a={a} không hợp lệ!")
        
        result = ""
        for char in plaintext.upper():
            if char in self.alphabet:
                p = ord(char) - ord('A')
                c = (a * p + b) % self.mod
                result += chr(c + ord('A'))
            else:
                result += char
        return result
    
    def decrypt(self, ciphertext: str, a: int, b: int) -> str:
        if not self.is_valid_key(a):
            return ""
        
        a_inv = self.mod_inverse(a)
        if a_inv == -1:
            return ""
        
        result = ""
        for char in ciphertext.upper():
            if char in self.alphabet:
                c = ord(char) - ord('A')
                p = (a_inv * (c - b)) % self.mod
                result += chr(p + ord('A'))
            else:
                result += char
        return result
    
    def score_text(self, text: str) -> float:
        """Tính điểm văn bản dựa trên tần suất chữ cái"""
        if not text:
            return 0
        
        english_freq = {
            'A': 8.17, 'B': 1.49, 'C': 2.78, 'D': 4.25,
            'E': 12.70, 'F': 2.23, 'G': 2.02, 'H': 6.09,
            'I': 6.97, 'J': 0.15, 'K': 0.77, 'L': 4.03,
            'M': 2.41, 'N': 6.75, 'O': 7.51, 'P': 1.93,
            'Q': 0.10, 'R': 5.99, 'S': 6.33, 'T': 9.06,
            'U': 2.76, 'V': 0.98, 'W': 2.36, 'X': 0.15,
            'Y': 1.97, 'Z': 0.07
        }
        
        total = 0
        freq = {}
        for char in text.upper():
            if char in self.alphabet:
                freq[char] = freq.get(char, 0) + 1
                total += 1
        
        if total == 0:
            return 0
        
        chi_square = 0
        for char in self.alphabet:
            observed = freq.get(char, 0)
            expected = english_freq.get(char, 0) * total / 100
            if expected > 0:
                chi_square += ((observed - expected) ** 2) / expected
        
        return max(0, 100 - chi_square * 2)
    
    def break_affine(self, ciphertext: str, top_n: int = 10) -> Dict[str, Any]:
        """Thám mã Affine bằng Brute Force"""
        try:
            # Làm sạch văn bản
            ciphertext_clean = ''.join(c.upper() for c in ciphertext if c.isalpha())
            
            if not ciphertext_clean:
                return {
                    'success': False,
                    'error': 'Văn bản không có chữ cái',
                    'cipher_type': 'affine',
                    'method': 'Brute Force',
                    'results': [],
                    'best': None,
                    'key': None,
                    'plaintext': '',
                    'score': 0
                }
            
            # Lấy tất cả khóa hợp lệ
            all_keys = []
            for a in self.valid_a:
                for b in range(26):
                    all_keys.append((a, b))
            
            results = []
            print(f"   🔍 Đang thử {len(all_keys)} khóa Affine...")
            
            for a, b in all_keys:
                try:
                    plaintext = self.decrypt(ciphertext_clean, a, b)
                    if plaintext:
                        score = self.score_text(plaintext)
                        results.append({
                            'key': (a, b),
                            'plaintext': plaintext,
                            'score': score
                        })
                except:
                    continue
            
            # Sắp xếp theo điểm
            results.sort(key=lambda x: x['score'], reverse=True)
            
            # In top 5
            print(f"   📊 Top 5 kết quả:")
            for i, r in enumerate(results[:5]):
                print(f"      #{i+1}: a={r['key'][0]}, b={r['key'][1]}, score={r['score']:.2f}")
                print(f"          {r['plaintext'][:50]}...")
            
            # Lấy top_n
            top_results = results[:top_n]
            best = top_results[0] if top_results else None
            
            return {
                'success': True,
                'cipher_type': 'affine',
                'method': 'Brute Force',
                'results': top_results,
                'best': best,
                'key': best['key'] if best else None,
                'plaintext': best['plaintext'] if best else '',
                'score': best['score'] if best else 0,
                'total_keys_tried': len(all_keys)
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'cipher_type': 'affine',
                'method': 'Brute Force',
                'results': [],
                'best': None,
                'key': None,
                'plaintext': '',
                'score': 0
            }