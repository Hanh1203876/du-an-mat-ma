from collections import Counter
import matplotlib.pyplot as plt
import numpy as np

class FrequencyAnalysis:
    """Phân tích tần suất chữ cái - Phương pháp thám mã dựa trên thống kê ngôn ngữ"""
    
    def __init__(self):
        # Tần suất chữ cái trong tiếng Anh (theo thống kê)
        self.english_freq = {
            'E': 12.70, 'T': 9.06, 'A': 8.17, 'O': 7.51, 'I': 6.97,
            'N': 6.75, 'S': 6.33, 'H': 6.09, 'R': 5.99, 'D': 4.25,
            'L': 4.03, 'C': 2.78, 'U': 2.76, 'M': 2.41, 'W': 2.36,
            'F': 2.23, 'G': 2.02, 'Y': 2.02, 'P': 1.93, 'B': 1.29,
            'V': 0.98, 'K': 0.77, 'J': 0.15, 'X': 0.15, 'Q': 0.10,
            'Z': 0.07
        }
        
        # Thứ tự các chữ cái theo tần suất giảm dần
        self.freq_order = 'ETAOINSHRDLCUMWFGYPBVKJXQZ'
        
        # Bigram phổ biến trong tiếng Anh
        self.common_bigrams = ['TH', 'HE', 'IN', 'ER', 'AN', 'RE', 'ON', 'AT', 'EN', 'ND',
                              'ST', 'OR', 'ES', 'TI', 'OF', 'IT', 'ED', 'IS', 'OU', 'TE']
        
        # Trigram phổ biến trong tiếng Anh
        self.common_trigrams = ['THE', 'AND', 'ING', 'ION', 'TIO', 'ENT', 'FOR', 'NCE',
                               'TIS', 'RES', 'ERS', 'ITH', 'HIS', 'THA', 'TER']
        
        # Tần suất bigram trong tiếng Anh
        self.bigram_freq = {
            'TH': 3.88, 'HE': 3.68, 'IN': 2.28, 'ER': 2.18, 'AN': 2.14,
            'RE': 1.74, 'ON': 1.68, 'AT': 1.58, 'EN': 1.42, 'ND': 1.38,
            'ST': 1.34, 'OR': 1.28, 'ES': 1.26, 'TI': 1.24, 'OF': 1.20,
            'IT': 1.18, 'ED': 1.16, 'IS': 1.12, 'OU': 1.10, 'TE': 1.08
        }
    
    def clean_text(self, text):
        """Làm sạch văn bản - chỉ giữ lại chữ cái"""
        return ''.join(c.upper() for c in text if c.isalpha())
    
    def calculate_frequency(self, text):
        """Tính tần suất xuất hiện của từng chữ cái trong văn bản"""
        text = self.clean_text(text)
        if not text:
            return {}
        
        n = len(text)
        freq = Counter(text)
        
        # Tính phần trăm
        freq_percent = {}
        for char in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ':
            freq_percent[char] = (freq.get(char, 0) / n) * 100
        
        return freq_percent
    
    def calculate_bigram_frequency(self, text):
        """Tính tần suất bigram trong văn bản"""
        text = self.clean_text(text)
        if len(text) < 2:
            return {}
        
        bigrams = [text[i:i+2] for i in range(len(text) - 1)]
        freq = Counter(bigrams)
        
        # Tính phần trăm
        n = len(bigrams)
        freq_percent = {}
        for bigram, count in freq.most_common(20):
            freq_percent[bigram] = (count / n) * 100
        
        return freq_percent
    
    def calculate_trigram_frequency(self, text):
        """Tính tần suất trigram trong văn bản"""
        text = self.clean_text(text)
        if len(text) < 3:
            return {}
        
        trigrams = [text[i:i+3] for i in range(len(text) - 2)]
        freq = Counter(trigrams)
        
        # Tính phần trăm
        n = len(trigrams)
        freq_percent = {}
        for trigram, count in freq.most_common(20):
            freq_percent[trigram] = (count / n) * 100
        
        return freq_percent
    
    def frequency_score(self, text):
        """Tính điểm dựa trên tần suất chữ cái - cao hơn = giống tiếng Anh hơn"""
        text = self.clean_text(text)
        if len(text) < 50:
            return 0
        
        # Tính tần suất
        freq = self.calculate_frequency(text)
        
        # So sánh với tần suất tiếng Anh
        score = 0
        for char in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ':
            # Tính độ tương quan
            diff = abs(freq.get(char, 0) - self.english_freq.get(char, 0))
            score += (1 - diff / 15) * 10  # Normalize
        
        # Điểm cho top 6 chữ cái phổ biến nhất
        sorted_letters = ''.join([pair[0] for pair in Counter(text).most_common(6)])
        for i, c in enumerate(sorted_letters):
            if i < 6 and c == self.freq_order[i]:
                score += (6 - i) * 10
        
        return score
    
    def bigram_score(self, text):
        """Tính điểm dựa trên bigram"""
        text = self.clean_text(text)
        if len(text) < 10:
            return 0
        
        bigram_freq = self.calculate_bigram_frequency(text)
        
        score = 0
        for bigram in self.common_bigrams[:10]:
            if bigram in bigram_freq:
                score += 10
        
        # Kiểm tra tỷ lệ bigram thông thường
        for bigram, freq in bigram_freq.items():
            if bigram in self.common_bigrams:
                score += 5
            elif bigram in self.bigram_freq:
                score += 3
        
        return score
    
    def trigram_score(self, text):
        """Tính điểm dựa trên trigram"""
        text = self.clean_text(text)
        if len(text) < 10:
            return 0
        
        trigram_freq = self.calculate_trigram_frequency(text)
        
        score = 0
        for trigram in self.common_trigrams[:10]:
            if trigram in trigram_freq:
                score += 15
        
        return score
    
    def total_score(self, text):
        """Tính tổng điểm kết hợp các phương pháp"""
        freq_score = self.frequency_score(text)
        bigram_score = self.bigram_score(text)
        trigram_score = self.trigram_score(text)
        
        return freq_score + bigram_score + trigram_score
    
    def find_best_shift(self, ciphertext):
        """Tìm shift tốt nhất cho Caesar bằng phân tích tần suất"""
        from ..ciphers.caesar import CaesarCipher
        caesar = CaesarCipher()
        
        results = []
        for shift in range(26):
            plaintext = caesar.decrypt(ciphertext, shift)
            score = self.total_score(plaintext)
            results.append({
                'shift': shift,
                'plaintext': plaintext,
                'score': score
            })
        
        results.sort(key=lambda x: x['score'], reverse=True)
        return results
    
    def plot_frequency(self, text, title="Frequency Analysis"):
        """Vẽ biểu đồ tần suất"""
        freq = self.calculate_frequency(text)
        if not freq:
            print("Không có dữ liệu để vẽ biểu đồ")
            return
        
        # Sắp xếp theo thứ tự bảng chữ cái
        letters = sorted(freq.keys())
        frequencies = [freq[letter] for letter in letters]
        
        plt.figure(figsize=(14, 7))
        
        # Vẽ cột
        bars = plt.bar(letters, frequencies, color='skyblue', edgecolor='black', alpha=0.7)
        
        # So sánh với tần suất tiếng Anh
        english_freq_values = [self.english_freq.get(c, 0) for c in letters]
        plt.plot(letters, english_freq_values, 'r-', linewidth=2, 
                label='Tiếng Anh chuẩn', marker='o', markersize=5)
        
        plt.xlabel('Chữ cái', fontsize=12)
        plt.ylabel('Tần suất (%)', fontsize=12)
        plt.title(title, fontsize=14, fontweight='bold')
        plt.xticks(rotation=45)
        plt.legend()
        plt.grid(True, alpha=0.3, linestyle='--')
        
        # Thêm giá trị trên cột
        for bar, freq in zip(bars, frequencies):
            height = bar.get_height()
            if height > 1:
                plt.text(bar.get_x() + bar.get_width()/2., height,
                        f'{freq:.1f}%', ha='center', va='bottom', fontsize=8)
        
        plt.tight_layout()
        plt.show()
    
    def plot_comparison(self, text, title="So sánh tần suất"):
        """So sánh tần suất của văn bản với tiếng Anh chuẩn"""
        text_freq = self.calculate_frequency(text)
        if not text_freq:
            print("Không có dữ liệu")
            return
        
        letters = sorted(set(text_freq.keys()) | set(self.english_freq.keys()))
        
        text_values = [text_freq.get(c, 0) for c in letters]
        english_values = [self.english_freq.get(c, 0) for c in letters]
        
        x = np.arange(len(letters))
        width = 0.35
        
        plt.figure(figsize=(14, 7))
        plt.bar(x - width/2, text_values, width, label='Văn bản cần phân tích', 
                color='skyblue', alpha=0.7, edgecolor='black')
        plt.bar(x + width/2, english_values, width, label='Tiếng Anh chuẩn', 
                color='orange', alpha=0.7, edgecolor='black')
        
        plt.xlabel('Chữ cái', fontsize=12)
        plt.ylabel('Tần suất (%)', fontsize=12)
        plt.title(title, fontsize=14, fontweight='bold')
        plt.xticks(x, letters, rotation=45)
        plt.legend()
        plt.grid(True, alpha=0.3, linestyle='--')
        
        plt.tight_layout()
        plt.show()
    
    def plot_bigram_heatmap(self, text):
        """Vẽ heatmap cho bigram phổ biến"""
        bigram_freq = self.calculate_bigram_frequency(text)
        if not bigram_freq:
            print("Không có dữ liệu bigram")
            return
        
        # Tạo ma trận 26x26
        matrix = np.zeros((26, 26))
        letters = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
        
        for i, c1 in enumerate(letters):
            for j, c2 in enumerate(letters):
                bigram = c1 + c2
                matrix[i][j] = bigram_freq.get(bigram, 0)
        
        plt.figure(figsize=(12, 10))
        plt.imshow(matrix, cmap='YlOrRd', aspect='auto')
        plt.colorbar(label='Tần suất (%)')
        plt.xlabel('Chữ cái thứ 2', fontsize=12)
        plt.ylabel('Chữ cái thứ 1', fontsize=12)
        plt.title('Heatmap Bigram', fontsize=14, fontweight='bold')
        plt.xticks(range(26), letters, rotation=90)
        plt.yticks(range(26), letters)
        plt.tight_layout()
        plt.show()
    
    def chi_square_test(self, text):
        """Kiểm định Chi-Square để đánh giá phân phối"""
        text = self.clean_text(text)
        if len(text) < 50:
            return 0
        
        freq = self.calculate_frequency(text)
        
        chi_square = 0
        n = len(text)
        for char in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ':
            observed = freq.get(char, 0) / 100 * n
            expected = self.english_freq.get(char, 0) / 100 * n
            if expected > 0:
                chi_square += ((observed - expected) ** 2) / expected
        
        return chi_square