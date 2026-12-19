import math
from collections import Counter

class IndexOfCoincidence:
    """Phân tích chỉ số trùng hợp (Index of Coincidence) - Dùng để tìm độ dài khóa cho Vigenère"""
    
    def __init__(self):
        # IC trung bình của tiếng Anh
        self.english_ic = 0.0667
        # IC của văn bản ngẫu nhiên
        self.random_ic = 0.0385
        
        # Khoảng IC cho các ngôn ngữ khác nhau
        self.language_ic = {
            'English': 0.0667,
            'French': 0.0778,
            'German': 0.0762,
            'Italian': 0.0738,
            'Portuguese': 0.0721,
            'Spanish': 0.0770,
            'Russian': 0.0529,
            'Arabic': 0.0424,
            'Japanese': 0.0819,
            'Chinese': 0.0640
        }
    
    def calculate_ic(self, text):
        """Tính chỉ số trùng hợp cho một văn bản"""
        text = ''.join(c.upper() for c in text if c.isalpha())
        if len(text) < 2:
            return 0
        
        n = len(text)
        freq = Counter(text)
        
        # IC = sum(f_i * (f_i - 1)) / (n * (n - 1))
        ic = sum(count * (count - 1) for count in freq.values())
        ic = ic / (n * (n - 1))
        
        return ic
    
    def calculate_average_ic(self, text, key_length):
        """Tính IC trung bình khi chia văn bản thành key_length nhóm"""
        text = ''.join(c.upper() for c in text if c.isalpha())
        if len(text) < 2 or key_length < 1:
            return 0
        
        # Chia thành key_length nhóm
        groups = [''] * key_length
        for i, char in enumerate(text):
            groups[i % key_length] += char
        
        # Tính IC trung bình
        avg_ic = sum(self.calculate_ic(group) for group in groups) / key_length
        
        return avg_ic
    
    def find_key_length(self, ciphertext, max_len=30, min_len=1):
        """Tìm độ dài khóa bằng phương pháp IC"""
        ciphertext = ''.join(c.upper() for c in ciphertext if c.isalpha())
        if len(ciphertext) < 50:
            return 0
        
        results = {}
        for length in range(min_len, max_len + 1):
            avg_ic = self.calculate_average_ic(ciphertext, length)
            results[length] = avg_ic
        
        # Sắp xếp theo IC giảm dần
        sorted_results = sorted(results.items(), key=lambda x: x[1], reverse=True)
        
        # Chọn độ dài khóa có IC gần với IC tiếng Anh nhất
        best_length = min_len
        best_score = float('inf')
        
        for length, ic in sorted_results:
            # Điểm càng nhỏ càng tốt
            score = abs(ic - self.english_ic) * 1000
            # Thưởng nếu IC cao
            if ic > self.random_ic + 0.01:
                score -= 50
            # Phạt nếu độ dài quá lớn
            if length > 20:
                score += length
            
            if score < best_score:
                best_score = score
                best_length = length
        
        return best_length
    
    def find_key_length_kasiski(self, ciphertext, max_len=30):
        """Tìm độ dài khóa bằng phương pháp Kasiski"""
        ciphertext = ''.join(c.upper() for c in ciphertext if c.isalpha())
        if len(ciphertext) < 50:
            return 0
        
        # Tìm các đoạn lặp lại
        distances = []
        min_len = 3
        
        for i in range(len(ciphertext) - min_len):
            for length in range(min_len, min(10, len(ciphertext) - i)):
                substr = ciphertext[i:i+length]
                # Tìm vị trí tiếp theo của substr
                next_pos = ciphertext.find(substr, i + 1)
                if next_pos != -1:
                    distances.append(next_pos - i)
                    break
        
        if not distances:
            return self.find_key_length(ciphertext, max_len)
        
        # Tìm UCLN của các khoảng cách
        from math import gcd
        from functools import reduce
        
        # Lấy các khoảng cách nhỏ
        small_distances = [d for d in distances if d < 100]
        if small_distances:
            # Tìm các ước số chung
            factors = {}
            for d in small_distances:
                for i in range(2, min(d, max_len + 1)):
                    if d % i == 0:
                        factors[i] = factors.get(i, 0) + 1
            
            if factors:
                # Chọn số có tần suất xuất hiện cao nhất
                return max(factors.items(), key=lambda x: x[1])[0]
        
        # Nếu không tìm được, dùng IC
        return self.find_key_length(ciphertext, max_len)
    
    def crack_vigenere(self, ciphertext, max_len=30):
        """Giải mã Vigenère bằng IC"""
        from ..ciphers.vigenere import VigenereCipher
        from .frequency_analysis import FrequencyAnalysis
        
        vigenere = VigenereCipher()
        fa = FrequencyAnalysis()
        
        # Tìm độ dài khóa
        key_len = self.find_key_length(ciphertext, max_len)
        if key_len == 0:
            return None
        
        # Tách thành các nhóm
        ciphertext = ''.join(c.upper() for c in ciphertext if c.isalpha())
        groups = [''] * key_len
        for i, char in enumerate(ciphertext):
            groups[i % key_len] += char
        
        # Giải từng nhóm bằng phân tích tần suất
        key = ''
        for group in groups:
            # Tìm shift tốt nhất cho group
            best_shift = 0
            best_score = -1
            
            for shift in range(26):
                # Giải mã Caesar
                decrypted = ''
                for char in group:
                    if char.isalpha():
                        idx = (ord(char) - ord('A') - shift) % 26
                        decrypted += chr(ord('A') + idx)
                    else:
                        decrypted += char
                
                score = fa.total_score(decrypted)
                if score > best_score:
                    best_score = score
                    best_shift = shift
            
            key += chr(ord('A') + best_shift)
        
        return key
    
    def detect_language(self, text):
        """Phát hiện ngôn ngữ dựa trên IC"""
        ic = self.calculate_ic(text)
        
        # Tìm ngôn ngữ gần nhất
        best_lang = None
        best_diff = float('inf')
        
        for lang, lang_ic in self.language_ic.items():
            diff = abs(ic - lang_ic)
            if diff < best_diff:
                best_diff = diff
                best_lang = lang
        
        # Nếu IC quá xa các ngôn ngữ, có thể là văn bản mã hóa
        if best_diff > 0.02:
            return "Unknown (possibly encrypted)"
        
        return best_lang
    
    def is_encrypted_text(self, text):
        """Kiểm tra văn bản có phải đã mã hóa không"""
        ic = self.calculate_ic(text)
        
        # IC gần với ngẫu nhiên thì có thể đã mã hóa
        if abs(ic - self.random_ic) < 0.01:
            return True
        
        # IC gần với tiếng Anh thì có thể chưa mã hóa
        if abs(ic - self.english_ic) < 0.01:
            return False
        
        # Trung gian: có thể là mã hóa đa bảng
        return ic < 0.05
    
    def analyze_vigenere_strength(self, ciphertext):
        """Phân tích độ mạnh của mã Vigenère"""
        ic = self.calculate_ic(ciphertext)
        
        # Đánh giá dựa trên IC
        if ic < 0.04:
            return "Weak - Very likely Vigenère with short key"
        elif ic < 0.05:
            return "Medium - Possibly Vigenère"
        elif ic < 0.06:
            return "Strong - May not be Vigenère"
        else:
            return "Very Strong - Not Vigenère"
    
    def plot_ic_results(self, ciphertext, max_len=30):
        """Vẽ biểu đồ IC cho các độ dài khóa khác nhau"""
        import matplotlib.pyplot as plt
        
        ciphertext = ''.join(c.upper() for c in ciphertext if c.isalpha())
        if len(ciphertext) < 50:
            print("Văn bản quá ngắn để phân tích")
            return
        
        lengths = list(range(1, max_len + 1))
        ic_values = [self.calculate_average_ic(ciphertext, length) for length in lengths]
        
        plt.figure(figsize=(12, 6))
        
        # Vẽ đường IC
        plt.plot(lengths, ic_values, 'b-o', linewidth=2, markersize=6, label='IC thực tế')
        
        # Vẽ đường tham khảo
        plt.axhline(y=self.english_ic, color='r', linestyle='--', 
                   label=f'IC Tiếng Anh ({self.english_ic:.4f})', linewidth=2)
        plt.axhline(y=self.random_ic, color='g', linestyle='--', 
                   label=f'IC Ngẫu nhiên ({self.random_ic:.4f})', linewidth=2)
        
        # Đánh dấu độ dài khóa tối ưu
        best_len = self.find_key_length(ciphertext, max_len)
        if best_len > 0:
            best_ic = self.calculate_average_ic(ciphertext, best_len)
            plt.scatter([best_len], [best_ic], color='red', s=100, zorder=5,
                       label=f'Độ dài khóa tối ưu: {best_len}')
        
        plt.xlabel('Độ dài khóa', fontsize=12)
        plt.ylabel('IC trung bình', fontsize=12)
        plt.title('Phân tích Index of Coincidence cho Vigenère', fontsize=14, fontweight='bold')
        plt.legend()
        plt.grid(True, alpha=0.3, linestyle='--')
        plt.xticks(range(1, max_len + 1, 2))
        
        plt.tight_layout()
        plt.show()
        
        return best_len
    
    def visualize_groups_ic(self, ciphertext, key_len):
        """Hiển thị IC của từng nhóm khi chia theo độ dài khóa"""
        import matplotlib.pyplot as plt
        
        ciphertext = ''.join(c.upper() for c in ciphertext if c.isalpha())
        if len(ciphertext) < 50:
            print("Văn bản quá ngắn")
            return
        
        # Chia thành các nhóm
        groups = [''] * key_len
        for i, char in enumerate(ciphertext):
            groups[i % key_len] += char
        
        # Tính IC cho từng nhóm
        ic_values = [self.calculate_ic(group) for group in groups]
        
        plt.figure(figsize=(10, 6))
        
        # Vẽ biểu đồ IC từng nhóm
        x_pos = range(key_len)
        plt.bar(x_pos, ic_values, color='skyblue', alpha=0.7, edgecolor='black')
        
        # Đường tham khảo
        plt.axhline(y=self.english_ic, color='r', linestyle='--', 
                   label=f'IC Tiếng Anh ({self.english_ic:.4f})')
        plt.axhline(y=self.random_ic, color='g', linestyle='--', 
                   label=f'IC Ngẫu nhiên ({self.random_ic:.4f})')
        
        plt.xlabel('Vị trí trong khóa', fontsize=12)
        plt.ylabel('IC của từng nhóm', fontsize=12)
        plt.title(f'Phân tích IC từng nhóm (độ dài khóa = {key_len})', 
                 fontsize=14, fontweight='bold')
        plt.legend()
        plt.grid(True, alpha=0.3, linestyle='--')
        
        # Thêm giá trị trên cột
        for i, ic in enumerate(ic_values):
            plt.text(i, ic + 0.002, f'{ic:.3f}', ha='center', va='bottom', fontsize=9)
        
        plt.tight_layout()
        plt.show()