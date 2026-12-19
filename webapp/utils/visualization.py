"""
Module visualization dùng để vẽ biểu đồ và trực quan hóa dữ liệu
- Biểu đồ tần suất chữ cái
- Biểu đồ so sánh tần suất
- Heatmap bigram
- Biểu đồ IC
- Biểu đồ kết quả thám mã
"""

import matplotlib.pyplot as plt
import numpy as np
from collections import Counter
from typing import Dict, List, Optional, Tuple, Any


class Visualization:
    """
    Lớp chứa các phương thức vẽ biểu đồ
    Hỗ trợ matplotlib để vẽ biểu đồ tần suất, heatmap, v.v.
    """
    
    def __init__(self):
        """Khởi tạo với font và style mặc định"""
        # Cấu hình font cho tiếng Việt
        try:
            plt.rcParams['font.sans-serif'] = ['Arial Unicode MS', 'DejaVu Sans', 'sans-serif']
            plt.rcParams['axes.unicode_minus'] = False
        except:
            pass
        
        # Màu sắc mặc định
        self.colors = [
            '#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7',
            '#DDA0DD', '#98D8C8', '#F7DC6F', '#BB8FCE', '#85C1E9'
        ]
        
        # Tần suất tiếng Anh chuẩn
        self.english_freq = {
            'E': 12.70, 'T': 9.06, 'A': 8.17, 'O': 7.51, 'I': 6.97,
            'N': 6.75, 'S': 6.33, 'H': 6.09, 'R': 5.99, 'D': 4.25,
            'L': 4.03, 'C': 2.78, 'U': 2.76, 'M': 2.41, 'W': 2.36,
            'F': 2.23, 'G': 2.02, 'Y': 2.02, 'P': 1.93, 'B': 1.29,
            'V': 0.98, 'K': 0.77, 'J': 0.15, 'X': 0.15, 'Q': 0.10,
            'Z': 0.07
        }
    
    # ==================== BIỂU ĐỒ TẦN SUẤT ====================
    
    def plot_frequency(self, text: str, title: str = "Frequency Analysis", 
                       show_english: bool = False) -> None:
        """
        Vẽ biểu đồ tần suất chữ cái
        
        Args:
            text: Văn bản cần phân tích
            title: Tiêu đề biểu đồ
            show_english: Hiển thị so sánh với tiếng Anh
        """
        from collections import Counter
        
        # Làm sạch và tính tần suất
        text = ''.join(c.upper() for c in text if c.isalpha())
        if not text:
            print("Không có dữ liệu để vẽ biểu đồ")
            return
        
        freq = Counter(text)
        n = len(text)
        
        # Sắp xếp theo bảng chữ cái
        letters = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
        frequencies = [(freq.get(c, 0) / n) * 100 for c in letters]
        
        # Vẽ biểu đồ
        fig, ax = plt.subplots(figsize=(14, 7))
        
        # Vẽ cột
        bars = ax.bar(letters, frequencies, color='skyblue', 
                      edgecolor='navy', alpha=0.7, linewidth=1.5)
        
        # Thêm giá trị trên cột
        for bar, freq_val in zip(bars, frequencies):
            if freq_val > 0.5:
                ax.text(bar.get_x() + bar.get_width()/2., bar.get_height() + 0.3,
                       f'{freq_val:.1f}%', ha='center', va='bottom', fontsize=9)
        
        # So sánh với tiếng Anh
        if show_english:
            english_values = [self.english_freq.get(c, 0) for c in letters]
            ax.plot(letters, english_values, 'r-', linewidth=2.5, 
                   label='Tiếng Anh chuẩn', marker='o', markersize=6)
            ax.legend(loc='upper right')
        
        ax.set_xlabel('Chữ cái', fontsize=12, fontweight='bold')
        ax.set_ylabel('Tần suất (%)', fontsize=12, fontweight='bold')
        ax.set_title(title, fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.3, linestyle='--')
        ax.set_ylim(0, max(max(frequencies), max(english_values if show_english else [0])) * 1.2)
        
        plt.tight_layout()
        plt.show()
    
    def plot_frequency_comparison(self, text1: str, text2: str, 
                                   label1: str = "Văn bản 1", 
                                   label2: str = "Văn bản 2") -> None:
        """
        So sánh tần suất của hai văn bản
        
        Args:
            text1: Văn bản thứ nhất
            text2: Văn bản thứ hai
            label1: Nhãn cho văn bản 1
            label2: Nhãn cho văn bản 2
        """
        from collections import Counter
        
        # Tính tần suất
        text1 = ''.join(c.upper() for c in text1 if c.isalpha())
        text2 = ''.join(c.upper() for c in text2 if c.isalpha())
        
        if not text1 or not text2:
            print("Không có dữ liệu để so sánh")
            return
        
        freq1 = Counter(text1)
        freq2 = Counter(text2)
        n1 = len(text1)
        n2 = len(text2)
        
        letters = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
        freq1_values = [(freq1.get(c, 0) / n1) * 100 for c in letters]
        freq2_values = [(freq2.get(c, 0) / n2) * 100 for c in letters]
        
        # Vẽ biểu đồ
        x = np.arange(len(letters))
        width = 0.35
        
        fig, ax = plt.subplots(figsize=(14, 7))
        
        ax.bar(x - width/2, freq1_values, width, label=label1, 
               color='skyblue', alpha=0.7, edgecolor='black')
        ax.bar(x + width/2, freq2_values, width, label=label2, 
               color='orange', alpha=0.7, edgecolor='black')
        
        ax.set_xlabel('Chữ cái', fontsize=12, fontweight='bold')
        ax.set_ylabel('Tần suất (%)', fontsize=12, fontweight='bold')
        ax.set_title('So sánh tần suất chữ cái', fontsize=14, fontweight='bold')
        ax.set_xticks(x)
        ax.set_xticklabels(letters)
        ax.legend(loc='upper right')
        ax.grid(True, alpha=0.3, linestyle='--')
        
        plt.tight_layout()
        plt.show()
    
    # ==================== HEATMAP BIGRAM ====================
    
    def plot_bigram_heatmap(self, text: str, top_n: int = 20) -> None:
        """
        Vẽ heatmap cho các bigram phổ biến
        
        Args:
            text: Văn bản cần phân tích
            top_n: Số lượng bigram hiển thị
        """
        text = ''.join(c.upper() for c in text if c.isalpha())
        if len(text) < 2:
            print("Văn bản quá ngắn để phân tích bigram")
            return
        
        # Tính tần suất bigram
        bigrams = [text[i:i+2] for i in range(len(text) - 1)]
        bigram_freq = Counter(bigrams)
        
        # Lấy top_n bigram phổ biến nhất
        top_bigrams = bigram_freq.most_common(top_n)
        
        if not top_bigrams:
            print("Không có bigram")
            return
        
        # Tạo dữ liệu cho heatmap
        bigram_names = [b[0] for b in top_bigrams]
        bigram_values = [b[1] for b in top_bigrams]
        total = sum(bigram_values)
        bigram_percent = [(v / total) * 100 for v in bigram_values]
        
        # Vẽ heatmap dạng thanh ngang
        fig, ax = plt.subplots(figsize=(12, max(6, len(top_bigrams) * 0.3)))
        
        y_pos = np.arange(len(bigram_names))
        colors = plt.cm.YlOrRd(np.array(bigram_percent) / max(bigram_percent))
        
        bars = ax.barh(y_pos, bigram_percent, color=colors, edgecolor='black', linewidth=0.5)
        
        # Thêm giá trị
        for i, (bar, percent) in enumerate(zip(bars, bigram_percent)):
            ax.text(bar.get_width() + 0.2, bar.get_y() + bar.get_height()/2,
                   f'{percent:.2f}%', va='center', fontsize=9)
        
        ax.set_yticks(y_pos)
        ax.set_yticklabels(bigram_names)
        ax.invert_yaxis()
        ax.set_xlabel('Tần suất (%)', fontsize=12, fontweight='bold')
        ax.set_title('Top Bigram phổ biến', fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.3, linestyle='--', axis='x')
        
        plt.tight_layout()
        plt.show()
    
    # ==================== BIỂU ĐỒ IC ====================
    
    def plot_ic_results(self, ic_data: Dict[int, float], 
                        title: str = "Index of Coincidence Analysis") -> None:
        """
        Vẽ biểu đồ kết quả phân tích IC
        
        Args:
            ic_data: Dictionary {độ_dài_khóa: giá_trị_IC}
            title: Tiêu đề biểu đồ
        """
        if not ic_data:
            print("Không có dữ liệu IC")
            return
        
        lengths = sorted(ic_data.keys())
        ic_values = [ic_data[l] for l in lengths]
        
        fig, ax = plt.subplots(figsize=(12, 6))
        
        # Vẽ đường IC
        ax.plot(lengths, ic_values, 'b-o', linewidth=2.5, markersize=8, 
                label='IC thực tế', color='#2E86C1')
        
        # Đường tham khảo
        ax.axhline(y=0.0667, color='r', linestyle='--', linewidth=2, 
                   label='IC Tiếng Anh (0.0667)')
        ax.axhline(y=0.0385, color='g', linestyle='--', linewidth=2, 
                   label='IC Ngẫu nhiên (0.0385)')
        
        # Đánh dấu độ dài khóa tối ưu
        best_len = max(ic_data.items(), key=lambda x: x[1])[0]
        best_ic = ic_data[best_len]
        ax.scatter([best_len], [best_ic], color='red', s=100, zorder=5,
                   label=f'Độ dài khóa tối ưu: {best_len}')
        
        ax.set_xlabel('Độ dài khóa', fontsize=12, fontweight='bold')
        ax.set_ylabel('IC trung bình', fontsize=12, fontweight='bold')
        ax.set_title(title, fontsize=14, fontweight='bold')
        ax.legend(loc='best')
        ax.grid(True, alpha=0.3, linestyle='--')
        ax.set_xticks(range(1, max(lengths) + 1, 2))
        
        plt.tight_layout()
        plt.show()
    
    # ==================== BIỂU ĐỒ KẾT QUẢ THÁM MÃ ====================
    
    def plot_crack_results(self, results: List[Dict], 
                           title: str = "Kết quả thám mã") -> None:
        """
        Vẽ biểu đồ kết quả thám mã
        
        Args:
            results: Danh sách kết quả với key và score
            title: Tiêu đề biểu đồ
        """
        if not results:
            print("Không có kết quả để hiển thị")
            return
        
        # Trích xuất dữ liệu
        keys = [str(r.get('key', f'Key {i}')) for i, r in enumerate(results[:20])]
        scores = [r.get('score', 0) for r in results[:20]]
        
        fig, ax = plt.subplots(figsize=(12, 6))
        
        # Vẽ cột
        colors = plt.cm.Greens(np.array(scores) / max(scores)) if max(scores) > 0 else ['blue'] * len(scores)
        bars = ax.bar(range(len(keys)), scores, color=colors, edgecolor='black', linewidth=1)
        
        # Thêm giá trị
        for bar, score in zip(bars, scores):
            ax.text(bar.get_x() + bar.get_width()/2., bar.get_height() + 0.5,
                   f'{score}', ha='center', va='bottom', fontsize=9)
        
        ax.set_xticks(range(len(keys)))
        ax.set_xticklabels(keys, rotation=45, ha='right')
        ax.set_xlabel('Khóa', fontsize=12, fontweight='bold')
        ax.set_ylabel('Điểm số', fontsize=12, fontweight='bold')
        ax.set_title(title, fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.3, linestyle='--', axis='y')
        
        plt.tight_layout()
        plt.show()
    
    # ==================== BIỂU ĐỒ COMPARE ====================
    
    def plot_compare_ciphers(self, results: Dict[str, float], 
                             title: str = "So sánh các phương pháp") -> None:
        """
        Vẽ biểu đồ so sánh các phương pháp thám mã
        
        Args:
            results: Dictionary {tên_phương_pháp: điểm_số}
            title: Tiêu đề biểu đồ
        """
        if not results:
            print("Không có dữ liệu để so sánh")
            return
        
        methods = list(results.keys())
        scores = list(results.values())
        
        fig, ax = plt.subplots(figsize=(10, 6))
        
        colors = plt.cm.Set3(np.linspace(0, 1, len(methods)))
        bars = ax.bar(methods, scores, color=colors, edgecolor='black', linewidth=1.5)
        
        # Thêm giá trị
        for bar, score in zip(bars, scores):
            ax.text(bar.get_x() + bar.get_width()/2., bar.get_height() + 0.5,
                   f'{score:.1f}', ha='center', va='bottom', fontsize=10, fontweight='bold')
        
        ax.set_ylabel('Điểm số', fontsize=12, fontweight='bold')
        ax.set_title(title, fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.3, linestyle='--', axis='y')
        
        plt.tight_layout()
        plt.show()
    
    # ==================== BIỂU ĐỒ HISTOGRAM ====================
    
    def plot_histogram(self, data: List[float], bins: int = 20, 
                       title: str = "Histogram", xlabel: str = "Giá trị", 
                       ylabel: str = "Tần suất") -> None:
        """
        Vẽ biểu đồ histogram
        
        Args:
            data: Danh sách dữ liệu
            bins: Số lượng bins
            title: Tiêu đề
            xlabel: Nhãn trục x
            ylabel: Nhãn trục y
        """
        fig, ax = plt.subplots(figsize=(10, 6))
        
        ax.hist(data, bins=bins, color='skyblue', edgecolor='black', alpha=0.7)
        
        ax.set_xlabel(xlabel, fontsize=12, fontweight='bold')
        ax.set_ylabel(ylabel, fontsize=12, fontweight='bold')
        ax.set_title(title, fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.3, linestyle='--', axis='y')
        
        plt.tight_layout()
        plt.show()
    
    # ==================== BIỂU ĐỒ PIE ====================
    
    def plot_pie(self, data: Dict[str, float], title: str = "Pie Chart") -> None:
        """
        Vẽ biểu đồ tròn
        
        Args:
            data: Dictionary {nhãn: giá_trị}
            title: Tiêu đề
        """
        if not data:
            print("Không có dữ liệu để vẽ")
            return
        
        labels = list(data.keys())
        values = list(data.values())
        
        fig, ax = plt.subplots(figsize=(10, 8))
        
        # Vẽ biểu đồ tròn
        wedges, texts, autotexts = ax.pie(values, labels=labels, autopct='%1.1f%%',
                                          startangle=90, colors=self.colors[:len(labels)])
        
        # Định dạng text
        for text in texts:
            text.set_fontsize(10)
            text.set_fontweight('bold')
        
        for autotext in autotexts:
            autotext.set_color('white')
            autotext.set_fontsize(10)
            autotext.set_fontweight('bold')
        
        ax.set_title(title, fontsize=14, fontweight='bold')
        ax.axis('equal')
        
        plt.tight_layout()
        plt.show()
    
    # ==================== BIỂU ĐỒ LINE ====================
    
    def plot_line(self, x_data: List, y_data: List, 
                  title: str = "Line Chart", xlabel: str = "X", 
                  ylabel: str = "Y", markers: bool = True) -> None:
        """
        Vẽ biểu đồ đường
        
        Args:
            x_data: Dữ liệu trục x
            y_data: Dữ liệu trục y
            title: Tiêu đề
            xlabel: Nhãn trục x
            ylabel: Nhãn trục y
            markers: Hiển thị marker
        """
        fig, ax = plt.subplots(figsize=(12, 6))
        
        if markers:
            ax.plot(x_data, y_data, 'b-o', linewidth=2, markersize=6)
        else:
            ax.plot(x_data, y_data, 'b-', linewidth=2)
        
        ax.set_xlabel(xlabel, fontsize=12, fontweight='bold')
        ax.set_ylabel(ylabel, fontsize=12, fontweight='bold')
        ax.set_title(title, fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.3, linestyle='--')
        
        plt.tight_layout()
        plt.show()
    
    # ==================== SAVE FIGURE ====================
    
    def save_figure(self, filename: str, dpi: int = 300) -> None:
        """
        Lưu biểu đồ hiện tại vào file
        
        Args:
            filename: Tên file
            dpi: Độ phân giải
        """
        plt.savefig(filename, dpi=dpi, bbox_inches='tight')
        print(f"Đã lưu biểu đồ vào: {filename}")


# ==================== CÁC HÀM RÚT GỌN ====================

def plot_frequency(text: str, title: str = "Frequency Analysis") -> None:
    """Hàm rút gọn để vẽ biểu đồ tần suất"""
    vis = Visualization()
    vis.plot_frequency(text, title)

def plot_ic_results(ic_data: Dict[int, float], title: str = "IC Analysis") -> None:
    """Hàm rút gọn để vẽ biểu đồ IC"""
    vis = Visualization()
    vis.plot_ic_results(ic_data, title)

def plot_crack_results(results: List[Dict], title: str = "Kết quả thám mã") -> None:
    """Hàm rút gọn để vẽ kết quả thám mã"""
    vis = Visualization()
    vis.plot_crack_results(results, title)