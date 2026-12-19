"""
Module helper chứa các hàm tiện ích hỗ trợ
- Xử lý chuỗi văn bản
- Đọc/ghi file
- Xử lý tiếng Việt không dấu
- Các hàm tiện ích khác
"""

import os
import re
import random
import string
import unicodedata
from typing import List, Optional, Tuple, Union
from typing import Dict, Union


class Helper:
    """
    Lớp chứa các phương thức tiện ích tĩnh
    Hỗ trợ xử lý văn bản, file, và các thao tác chung
    """
    
    # ==================== XỬ LÝ CHUỖI ====================
    
    @staticmethod
    def clean_text(text: str) -> str:
        """
        Làm sạch văn bản: chỉ giữ lại chữ cái, chuyển sang chữ hoa
        
        Args:
            text: Văn bản đầu vào
            
        Returns:
            Văn bản đã làm sạch
        """
        return ''.join(c.upper() for c in text if c.isalpha())
    
    @staticmethod
    def clean_text_with_spaces(text: str) -> str:
        """
        Làm sạch văn bản: giữ lại chữ cái và khoảng trắng
        
        Args:
            text: Văn bản đầu vào
            
        Returns:
            Văn bản đã làm sạch
        """
        return ''.join(c.upper() for c in text if c.isalpha() or c.isspace())
    
    @staticmethod
    def remove_vietnamese_tones(text: str) -> str:
        """
        Xóa dấu tiếng Việt (chuyển về dạng không dấu)
        
        Args:
            text: Văn bản tiếng Việt có dấu
            
        Returns:
            Văn bản không dấu
        """
        # Chuẩn hóa Unicode
        text = unicodedata.normalize('NFKD', text)
        
        # Xóa các ký tự tổ hợp (dấu)
        text = ''.join(c for c in text if not unicodedata.combining(c))
        
        # Thay thế các ký tự đặc biệt
        replacements = {
            'Đ': 'D', 'đ': 'd',
            'Ơ': 'O', 'ơ': 'o',
            'Ư': 'U', 'ư': 'u'
        }
        
        for old, new in replacements.items():
            text = text.replace(old, new)
        
        return text
    
    @staticmethod
    def remove_special_chars(text: str, keep_spaces: bool = True) -> str:
        """
        Xóa các ký tự đặc biệt khỏi văn bản
        
        Args:
            text: Văn bản đầu vào
            keep_spaces: Giữ lại khoảng trắng hay không
            
        Returns:
            Văn bản đã loại bỏ ký tự đặc biệt
        """
        if keep_spaces:
            return ''.join(c for c in text if c.isalnum() or c.isspace())
        else:
            return ''.join(c for c in text if c.isalnum())
    
    @staticmethod
    def is_english(text: str, threshold: float = 0.7) -> bool:
        """
        Kiểm tra văn bản có phải tiếng Anh không dựa trên tỷ lệ nguyên âm
        
        Args:
            text: Văn bản cần kiểm tra
            threshold: Ngưỡng xác định
            
        Returns:
            True nếu là tiếng Anh, False nếu không
        """
        text = Helper.clean_text(text)
        if len(text) < 10:
            return False
        
        # Tỷ lệ nguyên âm trong tiếng Anh khoảng 40%
        vowels = 'AEIOU'
        vowel_count = sum(1 for c in text if c in vowels)
        ratio = vowel_count / len(text) if len(text) > 0 else 0
        
        return 0.25 < ratio < 0.55
    
    @staticmethod
    def count_words(text: str) -> int:
        """
        Đếm số từ trong văn bản
        
        Args:
            text: Văn bản đầu vào
            
        Returns:
            Số từ
        """
        text = Helper.clean_text_with_spaces(text)
        words = text.split()
        return len(words)
    
    @staticmethod
    def split_into_chunks(text: str, chunk_size: int = 1000) -> List[str]:
        """
        Chia văn bản thành các đoạn nhỏ
        
        Args:
            text: Văn bản đầu vào
            chunk_size: Kích thước mỗi đoạn
            
        Returns:
            Danh sách các đoạn văn bản
        """
        text = Helper.clean_text(text)
        return [text[i:i+chunk_size] for i in range(0, len(text), chunk_size)]
    
    @staticmethod
    def get_text_statistics(text: str) -> Dict[str, Union[int, float]]:
        """
        Lấy thống kê cơ bản của văn bản
        
        Args:
            text: Văn bản đầu vào
            
        Returns:
            Dictionary chứa các thống kê
        """
        from collections import Counter
        
        original_len = len(text)
        clean_text = Helper.clean_text(text)
        clean_len = len(clean_text)
        
        # Tần suất chữ cái
        freq = Counter(clean_text)
        
        # Nguyên âm và phụ âm
        vowels = 'AEIOU'
        vowel_count = sum(1 for c in clean_text if c in vowels)
        consonant_count = clean_len - vowel_count
        
        return {
            'original_length': original_len,
            'clean_length': clean_len,
            'word_count': Helper.count_words(text),
            'vowel_count': vowel_count,
            'consonant_count': consonant_count,
            'vowel_ratio': vowel_count / clean_len if clean_len > 0 else 0,
            'unique_chars': len(freq),
            'frequency': freq
        }
    
    # ==================== XỬ LÝ FILE ====================
    
    @staticmethod
    def read_file(filepath: str, encoding: str = 'utf-8') -> Optional[str]:
        """
        Đọc nội dung từ file với nhiều encoding khác nhau
        
        Args:
            filepath: Đường dẫn file
            encoding: Mã hóa mặc định
            
        Returns:
            Nội dung file hoặc None nếu lỗi
        """
        if not os.path.exists(filepath):
            print(f"File không tồn tại: {filepath}")
            return None
        
        encodings = [encoding, 'utf-8', 'latin-1', 'cp1252', 'ascii']
        
        for enc in encodings:
            try:
                with open(filepath, 'r', encoding=enc) as f:
                    content = f.read()
                return content
            except UnicodeDecodeError:
                continue
            except Exception as e:
                print(f"Lỗi đọc file với encoding {enc}: {e}")
                continue
        
        print(f"Không thể đọc file: {filepath}")
        return None
    
    @staticmethod
    def write_file(filepath: str, content: str, encoding: str = 'utf-8') -> bool:
        """
        Ghi nội dung vào file
        
        Args:
            filepath: Đường dẫn file
            content: Nội dung cần ghi
            encoding: Mã hóa
            
        Returns:
            True nếu thành công, False nếu thất bại
        """
        try:
            # Tạo thư mục nếu chưa tồn tại
            os.makedirs(os.path.dirname(filepath), exist_ok=True)
            
            with open(filepath, 'w', encoding=encoding) as f:
                f.write(content)
            return True
        except Exception as e:
            print(f"Lỗi ghi file: {e}")
            return False
    
    @staticmethod
    def read_file_lines(filepath: str) -> Optional[List[str]]:
        """
        Đọc file và trả về danh sách các dòng
        
        Args:
            filepath: Đường dẫn file
            
        Returns:
            Danh sách các dòng hoặc None nếu lỗi
        """
        content = Helper.read_file(filepath)
        if content is None:
            return None
        return [line.strip() for line in content.splitlines() if line.strip()]
    
    @staticmethod
    def get_file_extension(filepath: str) -> str:
        """
        Lấy phần mở rộng của file
        
        Args:
            filepath: Đường dẫn file
            
        Returns:
            Phần mở rộng (ví dụ: '.txt', '.py')
        """
        return os.path.splitext(filepath)[1].lower()
    
    @staticmethod
    def get_file_size(filepath: str) -> Optional[int]:
        """
        Lấy kích thước file (bytes)
        
        Args:
            filepath: Đường dẫn file
            
        Returns:
            Kích thước file hoặc None nếu lỗi
        """
        try:
            return os.path.getsize(filepath)
        except Exception:
            return None
    
    # ==================== XỬ LÝ TIẾNG VIỆT ====================
    
    @staticmethod
    def vietnamese_to_english(text: str) -> str:
        """
        Chuyển đổi tiếng Việt sang dạng gần giống tiếng Anh
        
        Args:
            text: Văn bản tiếng Việt
            
        Returns:
            Văn bản đã chuyển đổi
        """
        # Chuẩn hóa Unicode
        text = unicodedata.normalize('NFKD', text)
        
        # Xóa dấu
        text = ''.join(c for c in text if not unicodedata.combining(c))
        
        # Thay thế các ký tự đặc biệt
        vietnamese_map = {
            'à': 'a', 'á': 'a', 'ả': 'a', 'ã': 'a', 'ạ': 'a',
            'ă': 'a', 'ằ': 'a', 'ắ': 'a', 'ẳ': 'a', 'ẵ': 'a', 'ặ': 'a',
            'â': 'a', 'ầ': 'a', 'ấ': 'a', 'ẩ': 'a', 'ẫ': 'a', 'ậ': 'a',
            'è': 'e', 'é': 'e', 'ẻ': 'e', 'ẽ': 'e', 'ẹ': 'e',
            'ê': 'e', 'ề': 'e', 'ế': 'e', 'ể': 'e', 'ễ': 'e', 'ệ': 'e',
            'ì': 'i', 'í': 'i', 'ỉ': 'i', 'ĩ': 'i', 'ị': 'i',
            'ò': 'o', 'ó': 'o', 'ỏ': 'o', 'õ': 'o', 'ọ': 'o',
            'ô': 'o', 'ồ': 'o', 'ố': 'o', 'ổ': 'o', 'ỗ': 'o', 'ộ': 'o',
            'ơ': 'o', 'ờ': 'o', 'ớ': 'o', 'ở': 'o', 'ỡ': 'o', 'ợ': 'o',
            'ù': 'u', 'ú': 'u', 'ủ': 'u', 'ũ': 'u', 'ụ': 'u',
            'ư': 'u', 'ừ': 'u', 'ứ': 'u', 'ử': 'u', 'ữ': 'u', 'ự': 'u',
            'ỳ': 'y', 'ý': 'y', 'ỷ': 'y', 'ỹ': 'y', 'ỵ': 'y',
            'đ': 'd',
            'À': 'A', 'Á': 'A', 'Ả': 'A', 'Ã': 'A', 'Ạ': 'A',
            'Ă': 'A', 'Ằ': 'A', 'Ắ': 'A', 'Ẳ': 'A', 'Ẵ': 'A', 'Ặ': 'A',
            'Â': 'A', 'Ầ': 'A', 'Ấ': 'A', 'Ẩ': 'A', 'Ẫ': 'A', 'Ậ': 'A',
            'È': 'E', 'É': 'E', 'Ẻ': 'E', 'Ẽ': 'E', 'Ẹ': 'E',
            'Ê': 'E', 'Ề': 'E', 'Ế': 'E', 'Ể': 'E', 'Ễ': 'E', 'Ệ': 'E',
            'Ì': 'I', 'Í': 'I', 'Ỉ': 'I', 'Ĩ': 'I', 'Ị': 'I',
            'Ò': 'O', 'Ó': 'O', 'Ỏ': 'O', 'Õ': 'O', 'Ọ': 'O',
            'Ô': 'O', 'Ồ': 'O', 'Ố': 'O', 'Ổ': 'O', 'Ỗ': 'O', 'Ộ': 'O',
            'Ơ': 'O', 'Ờ': 'O', 'Ớ': 'O', 'Ở': 'O', 'Ỡ': 'O', 'Ợ': 'O',
            'Ù': 'U', 'Ú': 'U', 'Ủ': 'U', 'Ũ': 'U', 'Ụ': 'U',
            'Ư': 'U', 'Ừ': 'U', 'Ứ': 'U', 'Ử': 'U', 'Ữ': 'U', 'Ự': 'U',
            'Ỳ': 'Y', 'Ý': 'Y', 'Ỷ': 'Y', 'Ỹ': 'Y', 'Ỵ': 'Y',
            'Đ': 'D'
        }
        
        for viet, eng in vietnamese_map.items():
            text = text.replace(viet, eng)
        
        return text
    
    @staticmethod
    def detect_language(text: str) -> str:
        """
        Phát hiện ngôn ngữ của văn bản (cơ bản)
        
        Args:
            text: Văn bản cần phát hiện
            
        Returns:
            Tên ngôn ngữ ('English', 'Vietnamese', 'Unknown')
        """
        text = text.lower()
        
        # Dấu hiệu nhận biết tiếng Việt
        vietnamese_chars = set('àáảãạăằắẳẵặâầấẩẫậèéẻẽẹêềếểễệìíỉĩịòóỏõọôồốổỗộơờớởỡợùúủũụưừứửữựỳýỷỹỵđ')
        
        viet_count = sum(1 for c in text if c in vietnamese_chars)
        
        if viet_count > 0:
            return 'Vietnamese'
        
        # Kiểm tra tiếng Anh
        if Helper.is_english(text):
            return 'English'
        
        return 'Unknown'
    
    # ==================== CÁC TIỆN ÍCH KHÁC ====================
    
    @staticmethod
    def normalize_keyword(keyword: str) -> str:
        """
        Chuẩn hóa từ khóa: loại bỏ ký tự đặc biệt, chuyển thành chữ hoa
        
        Args:
            keyword: Từ khóa cần chuẩn hóa
            
        Returns:
            Từ khóa đã chuẩn hóa
        """
        return ''.join(c.upper() for c in keyword if c.isalpha())
    
    @staticmethod
    def is_valid_keyword(keyword: str) -> bool:
        """
        Kiểm tra từ khóa có hợp lệ không
        
        Args:
            keyword: Từ khóa cần kiểm tra
            
        Returns:
            True nếu hợp lệ, False nếu không
        """
        if not keyword:
            return False
        
        # Chỉ chứa chữ cái
        return all(c.isalpha() for c in keyword)
    
    @staticmethod
    def format_time(seconds: float) -> str:
        """
        Định dạng thời gian
        
        Args:
            seconds: Số giây
            
        Returns:
            Chuỗi thời gian định dạng
        """
        if seconds < 60:
            return f"{seconds:.2f} giây"
        elif seconds < 3600:
            minutes = seconds / 60
            return f"{minutes:.2f} phút"
        else:
            hours = seconds / 3600
            return f"{hours:.2f} giờ"
    
    @staticmethod
    def generate_key_from_text(text: str, max_len: int = 20) -> str:
        """
        Tạo khóa từ văn bản
        
        Args:
            text: Văn bản đầu vào
            max_len: Độ dài tối đa của khóa
            
        Returns:
            Khóa đã tạo
        """
        text = Helper.clean_text(text)
        
        # Lấy các chữ cái đầu tiên
        key = text[:max_len]
        
        # Nếu khóa quá ngắn, thêm padding
        while len(key) < 8 and len(key) > 0:
            key += key
        
        return key[:max_len]
    
    @staticmethod
    def get_common_english_words() -> List[str]:
        """
        Lấy danh sách các từ tiếng Anh thông dụng
        
        Returns:
            Danh sách các từ
        """
        return [
            'THE', 'BE', 'TO', 'OF', 'AND', 'A', 'IN', 'THAT', 'HAVE', 'I',
            'IT', 'FOR', 'NOT', 'ON', 'WITH', 'HE', 'AS', 'YOU', 'DO', 'AT',
            'THIS', 'BUT', 'HIS', 'BY', 'FROM', 'THEY', 'WE', 'SAY', 'HER', 'SHE',
            'OR', 'AN', 'WILL', 'MY', 'ONE', 'ALL', 'WOULD', 'THERE', 'THEIR', 'WHAT',
            'SO', 'UP', 'OUT', 'IF', 'ABOUT', 'WHO', 'GET', 'WHICH', 'GO', 'ME',
            'SECURITY', 'ENCRYPTION', 'DECRYPTION', 'CIPHER', 'CRYPTOGRAPHY',
            'ALGORITHM', 'COMPUTER', 'SCIENCE', 'MATHEMATICS', 'DATA',
            'HELLO', 'WORLD', 'TEST', 'SAMPLE', 'DEMO', 'EXAMPLE'
        ]


# ==================== CÁC HÀM TIỆN ÍCH ĐỘC LẬP ====================

def clean_text(text: str) -> str:
    """Hàm rút gọn để làm sạch văn bản"""
    return Helper.clean_text(text)

def remove_vietnamese_tones(text: str) -> str:
    """Hàm rút gọn để xóa dấu tiếng Việt"""
    return Helper.remove_vietnamese_tones(text)

def read_file(filepath: str) -> Optional[str]:
    """Hàm rút gọn để đọc file"""
    return Helper.read_file(filepath)

def write_file(filepath: str, content: str) -> bool:
    """Hàm rút gọn để ghi file"""
    return Helper.write_file(filepath, content)

def clean_text_letters(text: str) -> str:
    """Làm sạch văn bản, chỉ giữ chữ cái"""
    return ''.join(c.upper() for c in text if c.isalpha())

def get_sample_text() -> str:
    """Lấy một đoạn văn mẫu"""
    samples = [
        "The quick brown fox jumps over the lazy dog",
        "Hello world this is a secret message for you",
        "Cryptography is the practice and study of secure communication",
        "Python is a powerful programming language for data science",
        "The early bird catches the worm but the second mouse gets the cheese",
        "In cryptography, encryption is the process of encoding information",
        "Modern cryptography uses complex mathematical algorithms",
        "Security is a fundamental concern in computer science",
        "The history of cryptography dates back to ancient times",
        "Data encryption standard was developed by IBM in the 1970s"
    ]
    return random.choice(samples)

def print_result(title: str, original: str, encrypted: str, decrypted: str):
    """In kết quả mã hóa/giải mã"""
    print("\n" + "="*50)
    print(f"KẾT QUẢ: {title}")
    print("="*50)
    print(f"Bản rõ:     {original}")
    print(f"Mã hóa:     {encrypted}")
    print(f"Giải mã:    {decrypted}")
    print(f"Thành công: {original == decrypted}")

def compare_texts(text1: str, text2: str) -> Dict:
    """So sánh hai văn bản"""
    t1 = clean_text(text1).upper()
    t2 = clean_text(text2).upper()
    return {
        'equal': t1 == t2,
        'length1': len(t1),
        'length2': len(t2),
        'diff_count': sum(1 for a, b in zip(t1, t2) if a != b) if len(t1) == len(t2) else None
    }

def generate_random_text(length: int = 100) -> str:
    """Tạo văn bản ngẫu nhiên"""
    words = get_sample_text().split()
    result = []
    while len(' '.join(result)) < length:
        result.append(random.choice(words))
    return ' '.join(result)

def count_words(text: str) -> int:
    """Đếm số từ trong văn bản"""
    return len(text.split())

def get_letter_distribution(text: str) -> Dict[str, int]:
    """Lấy phân phối chữ cái"""
    text = clean_text_letters(text)
    return {c: text.count(c) for c in string.ascii_uppercase}

def format_percentage(value: float, decimals: int = 2) -> str:
    """Định dạng phần trăm"""
    return f"{value:.{decimals}f}%"

# ============ TEST ============
if __name__ == "__main__":
    print("TEST HELPERS")
    print("="*40)
    text = get_sample_text()
    print(f"Văn bản mẫu: {text}")
    print(f"Số từ: {count_words(text)}")
    print(f"Phân phối chữ cái: {get_letter_distribution(text)}")