# src/utils/file_manager.py
"""
FILE MANAGER - Quản lý đọc/ghi file trong 3 thư mục:
- plaintext/: Văn bản gốc
- ciphertext/: Văn bản đã mã hóa
- results/: Kết quả phân tích
"""

import os
import json
from datetime import datetime
from typing import List, Dict, Optional, Any
from pathlib import Path

class FileManager:
    """
    Quản lý toàn bộ file trong dự án
    """
    
    def __init__(self, base_dir: str = "data"):
        """
        Khởi tạo File Manager
        
        Args:
            base_dir: Thư mục gốc chứa dữ liệu
        """
        self.base_dir = base_dir
        self.plaintext_dir = os.path.join(base_dir, "plaintext")
        self.ciphertext_dir = os.path.join(base_dir, "ciphertext")
        self.results_dir = os.path.join(base_dir, "results")
        
        # Tạo các thư mục nếu chưa tồn tại
        self._create_directories()
        
        # Tạo file mẫu nếu chưa có
        self._create_sample_files()
    
    # ============ TẠO THƯ MỤC ============
    
    def _create_directories(self):
        """Tạo các thư mục cần thiết"""
        dirs = [self.plaintext_dir, self.ciphertext_dir, self.results_dir]
        for dir_path in dirs:
            if not os.path.exists(dir_path):
                os.makedirs(dir_path)
                print(f"✅ Đã tạo thư mục: {dir_path}")
    
    # ============ TẠO FILE MẪU ============
    
    def _create_sample_files(self):
        """Tạo file mẫu trong thư mục plaintext nếu chưa có"""
        samples = [
            {
                'name': 'sample1.txt',
                'content': """The quick brown fox jumps over the lazy dog.
This is a simple sentence for testing encryption.
Cryptography is fascinating and important for security.
Python makes it easy to implement various ciphers.
Learning about encryption helps protect our data."""
            },
            {
                'name': 'sample2.txt',
                'content': """Hello world! This is a secret message.
We are learning about cryptography today.
The Caesar cipher is one of the oldest encryption methods.
Vigenere cipher is more secure than Caesar.
Playfair cipher encrypts pairs of letters at a time."""
            },
            {
                'name': 'sample3.txt',
                'content': """In cryptography, encryption is the process of encoding information.
This process converts the original representation of the information,
known as plaintext, into an alternative form known as ciphertext.
Decryption is the reverse process of encryption.
Modern cryptography uses complex mathematical algorithms."""
            }
        ]
        
        for sample in samples:
            file_path = os.path.join(self.plaintext_dir, sample['name'])
            if not os.path.exists(file_path):
                self._write_file(file_path, sample['content'])
                print(f"✅ Đã tạo file mẫu: {sample['name']}")
    
    # ============ ĐỌC FILE ============
    
    def read_plaintext(self, filename: str) -> Optional[str]:
        """
        Đọc file từ thư mục plaintext
        
        Args:
            filename: Tên file
            
        Returns:
            str: Nội dung file hoặc None nếu lỗi
        """
        return self._read_file(os.path.join(self.plaintext_dir, filename))
    
    def read_ciphertext(self, filename: str) -> Optional[str]:
        """
        Đọc file từ thư mục ciphertext
        
        Args:
            filename: Tên file
            
        Returns:
            str: Nội dung file hoặc None nếu lỗi
        """
        return self._read_file(os.path.join(self.ciphertext_dir, filename))
    
    def read_result(self, filename: str) -> Optional[str]:
        """
        Đọc file từ thư mục results
        
        Args:
            filename: Tên file
            
        Returns:
            str: Nội dung file hoặc None nếu lỗi
        """
        return self._read_file(os.path.join(self.results_dir, filename))
    
    def _read_file(self, file_path: str) -> Optional[str]:
        """
        Đọc file với encoding UTF-8
        
        Args:
            file_path: Đường dẫn file
            
        Returns:
            str: Nội dung file hoặc None nếu lỗi
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except FileNotFoundError:
            print(f"❌ Không tìm thấy file: {file_path}")
            return None
        except Exception as e:
            print(f"❌ Lỗi đọc file: {e}")
            return None
    
    # ============ GHI FILE ============
    
    def save_plaintext(self, filename: str, content: str) -> bool:
        """
        Lưu file vào thư mục plaintext
        
        Args:
            filename: Tên file
            content: Nội dung cần lưu
            
        Returns:
            bool: True nếu thành công
        """
        return self._write_file(os.path.join(self.plaintext_dir, filename), content)
    
    def save_ciphertext(self, filename: str, content: str, cipher_type: str = "") -> bool:
        """
        Lưu file vào thư mục ciphertext
        
        Args:
            filename: Tên file
            content: Nội dung cần lưu
            cipher_type: Loại cipher (để thêm vào tên file)
            
        Returns:
            bool: True nếu thành công
        """
        if cipher_type:
            name, ext = os.path.splitext(filename)
            filename = f"{name}_{cipher_type}{ext}"
        
        return self._write_file(os.path.join(self.ciphertext_dir, filename), content)
    
    def save_result(self, filename: str, content: str, add_timestamp: bool = True) -> bool:
        """
        Lưu file vào thư mục results
        
        Args:
            filename: Tên file
            content: Nội dung cần lưu
            add_timestamp: Thêm timestamp vào tên file
            
        Returns:
            bool: True nếu thành công
        """
        if add_timestamp:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            name, ext = os.path.splitext(filename)
            filename = f"{name}_{timestamp}{ext}"
        
        return self._write_file(os.path.join(self.results_dir, filename), content)
    
    def _write_file(self, file_path: str, content: str) -> bool:
        """
        Ghi file với encoding UTF-8
        
        Args:
            file_path: Đường dẫn file
            content: Nội dung cần ghi
            
        Returns:
            bool: True nếu thành công
        """
        try:
            # Tạo thư mục nếu chưa tồn tại
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"✅ Đã lưu file: {file_path}")
            return True
        except Exception as e:
            print(f"❌ Lỗi ghi file: {e}")
            return False
    
    # ============ LIỆT KÊ FILE ============
    
    def list_plaintext_files(self) -> List[str]:
        """Liệt kê tất cả file trong thư mục plaintext"""
        return self._list_files(self.plaintext_dir)
    
    def list_ciphertext_files(self) -> List[str]:
        """Liệt kê tất cả file trong thư mục ciphertext"""
        return self._list_files(self.ciphertext_dir)
    
    def list_result_files(self) -> List[str]:
        """Liệt kê tất cả file trong thư mục results"""
        return self._list_files(self.results_dir)
    
    def _list_files(self, directory: str) -> List[str]:
        """
        Liệt kê file trong thư mục
        
        Args:
            directory: Đường dẫn thư mục
            
        Returns:
            list: Danh sách tên file
        """
        try:
            if not os.path.exists(directory):
                return []
            files = [f for f in os.listdir(directory) 
                    if os.path.isfile(os.path.join(directory, f))]
            return sorted(files)
        except Exception as e:
            print(f"❌ Lỗi liệt kê file: {e}")
            return []
    
    def list_all_files(self) -> Dict[str, List[str]]:
        """
        Liệt kê tất cả file trong tất cả thư mục
        
        Returns:
            Dict: {thư_mục: [danh_sách_file]}
        """
        return {
            'plaintext': self.list_plaintext_files(),
            'ciphertext': self.list_ciphertext_files(),
            'results': self.list_result_files()
        }
    
    # ============ THÔNG TIN FILE ============
    
    def get_file_info(self, filename: str, file_type: str = "plaintext") -> Optional[Dict]:
        """
        Lấy thông tin về file
        
        Args:
            filename: Tên file
            file_type: Loại file ('plaintext', 'ciphertext', 'result')
            
        Returns:
            Dict: Thông tin file hoặc None nếu lỗi
        """
        if file_type == "plaintext":
            file_path = os.path.join(self.plaintext_dir, filename)
        elif file_type == "ciphertext":
            file_path = os.path.join(self.ciphertext_dir, filename)
        elif file_type == "result":
            file_path = os.path.join(self.results_dir, filename)
        else:
            return None
        
        if not os.path.exists(file_path):
            return None
        
        stats = os.stat(file_path)
        content = self._read_file(file_path)
        
        return {
            'name': filename,
            'path': file_path,
            'type': file_type,
            'size_bytes': stats.st_size,
            'size_kb': round(stats.st_size / 1024, 2),
            'size_mb': round(stats.st_size / (1024 * 1024), 3),
            'created': datetime.fromtimestamp(stats.st_ctime),
            'modified': datetime.fromtimestamp(stats.st_mtime),
            'char_count': len(content) if content else 0,
            'word_count': len(content.split()) if content else 0,
            'line_count': len(content.splitlines()) if content else 0,
            'is_empty': content is None or len(content.strip()) == 0
        }
    
    def get_all_files_info(self) -> Dict[str, List[Dict]]:
        """
        Lấy thông tin của tất cả file
        
        Returns:
            Dict: {thư_mục: [thông_tin_file]}
        """
        result = {}
        for file_type in ['plaintext', 'ciphertext', 'result']:
            files = getattr(self, f'list_{file_type}_files')()
            result[file_type] = []
            for filename in files:
                info = self.get_file_info(filename, file_type)
                if info:
                    result[file_type].append(info)
        return result
    
    # ============ XÓA FILE ============
    
    def delete_file(self, filename: str, file_type: str = "plaintext") -> bool:
        """
        Xóa file
        
        Args:
            filename: Tên file
            file_type: Loại file ('plaintext', 'ciphertext', 'result')
            
        Returns:
            bool: True nếu thành công
        """
        if file_type == "plaintext":
            file_path = os.path.join(self.plaintext_dir, filename)
        elif file_type == "ciphertext":
            file_path = os.path.join(self.ciphertext_dir, filename)
        elif file_type == "result":
            file_path = os.path.join(self.results_dir, filename)
        else:
            return False
        
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
                print(f"✅ Đã xóa file: {file_path}")
                return True
            else:
                print(f"❌ File không tồn tại: {file_path}")
                return False
        except Exception as e:
            print(f"❌ Lỗi xóa file: {e}")
            return False
    
    def delete_all_files(self, file_type: str = "plaintext", confirm: bool = True) -> bool:
        """
        Xóa tất cả file trong thư mục
        
        Args:
            file_type: Loại file ('plaintext', 'ciphertext', 'result')
            confirm: Yêu cầu xác nhận
            
        Returns:
            bool: True nếu thành công
        """
        if confirm:
            print(f"⚠️ Bạn có chắc muốn xóa tất cả file trong thư mục {file_type}? (y/n)")
            if input().strip().lower() != 'y':
                print("❌ Hủy thao tác")
                return False
        
        files = getattr(self, f'list_{file_type}_files')()
        success = True
        for filename in files:
            if not self.delete_file(filename, file_type):
                success = False
        
        return success
    
    # ============ ĐỔI TÊN FILE ============
    
    def rename_file(self, old_name: str, new_name: str, file_type: str = "plaintext") -> bool:
        """
        Đổi tên file
        
        Args:
            old_name: Tên cũ
            new_name: Tên mới
            file_type: Loại file
            
        Returns:
            bool: True nếu thành công
        """
        if file_type == "plaintext":
            old_path = os.path.join(self.plaintext_dir, old_name)
            new_path = os.path.join(self.plaintext_dir, new_name)
        elif file_type == "ciphertext":
            old_path = os.path.join(self.ciphertext_dir, old_name)
            new_path = os.path.join(self.ciphertext_dir, new_name)
        elif file_type == "result":
            old_path = os.path.join(self.results_dir, old_name)
            new_path = os.path.join(self.results_dir, new_name)
        else:
            return False
        
        try:
            if os.path.exists(old_path) and not os.path.exists(new_path):
                os.rename(old_path, new_path)
                print(f"✅ Đã đổi tên: {old_name} -> {new_name}")
                return True
            else:
                print(f"❌ Không thể đổi tên file!")
                return False
        except Exception as e:
            print(f"❌ Lỗi đổi tên: {e}")
            return False
    
    # ============ SAO CHÉP FILE ============
    
    def copy_file(self, filename: str, from_type: str, to_type: str, 
                  new_name: Optional[str] = None) -> bool:
        """
        Sao chép file giữa các thư mục
        
        Args:
            filename: Tên file
            from_type: Thư mục nguồn
            to_type: Thư mục đích
            new_name: Tên mới (nếu khác)
            
        Returns:
            bool: True nếu thành công
        """
        # Đọc nội dung
        content = getattr(self, f'read_{from_type}')(filename)
        if content is None:
            return False
        
        # Lưu vào thư mục đích
        save_name = new_name if new_name else filename
        return getattr(self, f'save_{to_type}')(save_name, content)
    
    # ============ THỐNG KÊ ============
    
    def get_statistics(self) -> Dict:
        """
        Lấy thống kê tổng quan
        
        Returns:
            Dict: Thống kê
        """
        stats = {}
        
        for file_type in ['plaintext', 'ciphertext', 'result']:
            files = getattr(self, f'list_{file_type}_files')()
            
            total_size = 0
            total_chars = 0
            total_words = 0
            total_lines = 0
            
            for filename in files:
                info = self.get_file_info(filename, file_type)
                if info:
                    total_size += info['size_bytes']
                    total_chars += info['char_count']
                    total_words += info['word_count']
                    total_lines += info['line_count']
            
            stats[file_type] = {
                'file_count': len(files),
                'total_size_bytes': total_size,
                'total_size_kb': round(total_size / 1024, 2),
                'total_size_mb': round(total_size / (1024 * 1024), 3),
                'total_chars': total_chars,
                'total_words': total_words,
                'total_lines': total_lines,
                'files': files
            }
        
        stats['total'] = {
            'file_count': sum(s['file_count'] for s in stats.values()),
            'total_size_bytes': sum(s['total_size_bytes'] for s in stats.values()),
            'total_size_kb': round(sum(s['total_size_bytes'] for s in stats.values()) / 1024, 2),
            'total_size_mb': round(sum(s['total_size_bytes'] for s in stats.values()) / (1024 * 1024), 3),
        }
        
        return stats
    
    # ============ HIỂN THỊ ============
    
    def show_directory_structure(self):
        """Hiển thị cấu trúc thư mục"""
        print("\n" + "="*60)
        print("📂 CẤU TRÚC THƯ MỤC DỮ LIỆU")
        print("="*60)
        
        for file_type in ['plaintext', 'ciphertext', 'result']:
            files = getattr(self, f'list_{file_type}_files')()
            dir_name = {
                'plaintext': 'PLAINTEXT',
                'ciphertext': 'CIPHERTEXT',
                'result': 'RESULTS'
            }[file_type]
            
            print(f"\n📁 {dir_name} ({len(files)} files):")
            if files:
                for i, f in enumerate(files, 1):
                    info = self.get_file_info(f, file_type)
                    if info:
                        print(f"  {i:2d}. 📄 {f}")
                        print(f"       📊 {info['size_kb']} KB | {info['char_count']} ký tự | {info['word_count']} từ")
            else:
                print("  (Không có file)")
    
    def show_statistics(self):
        """Hiển thị thống kê"""
        stats = self.get_statistics()
        
        print("\n" + "="*60)
        print("📊 THỐNG KÊ DỮ LIỆU")
        print("="*60)
        
        for file_type, data in stats.items():
            if file_type == 'total':
                continue
            
            dir_name = {
                'plaintext': 'PLAINTEXT',
                'ciphertext': 'CIPHERTEXT',
                'result': 'RESULTS'
            }[file_type]
            
            print(f"\n📁 {dir_name}:")
            print(f"  📄 Số file: {data['file_count']}")
            print(f"  📊 Dung lượng: {data['total_size_kb']} KB")
            print(f"  📝 Số ký tự: {data['total_chars']:,}")
            print(f"  📖 Số từ: {data['total_words']:,}")
            print(f"  📃 Số dòng: {data['total_lines']:,}")
        
        print(f"\n📊 TỔNG CỘNG:")
        print(f"  📄 Tổng số file: {stats['total']['file_count']}")
        print(f"  📊 Tổng dung lượng: {stats['total']['total_size_kb']} KB")
    
    def show_all(self):
        """Hiển thị tất cả thông tin"""
        self.show_directory_structure()
        self.show_statistics()

# ============ TEST ============
if __name__ == "__main__":
    # Tạo File Manager
    fm = FileManager()
    
    # Hiển thị cấu trúc
    fm.show_all()
    
    # Test đọc file
    print("\n" + "="*60)
    print(" TEST ĐỌC FILE")
    print("="*60)
    content = fm.read_plaintext('sample1.txt')
    if content:
        print(f"Nội dung sample1.txt:\n{content[:200]}...")
    
    # Test lưu file
    print("\n" + "="*60)
    print(" TEST LƯU FILE")
    print("="*60)
    fm.save_result("test.txt", "Đây là file test")