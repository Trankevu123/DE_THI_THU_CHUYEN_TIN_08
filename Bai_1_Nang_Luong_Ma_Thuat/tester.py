import os
import subprocess
import time
import sys
import platform

# --- CẤU HÌNH BÀI TOÁN ---
# Tự động nhận diện HĐH để chọn tên file thực thi phù hợp
EXE_NAME = "./sol_student" if platform.system() != "Windows" else "sol_student.exe"
TESTS_DIR = "tests"
TOTAL_TESTS = 40

def compile_cpp(cpp_file):
    print(f"[*] Đang biên dịch {cpp_file}...")
    # Thêm -std=c++14 để đảm bảo tương thích các hàm mới
    cmd = ["g++", "-O3", "-std=c++14", cpp_file, "-o", EXE_NAME]
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if res.returncode != 0:
        print("[✗] LỖI BIÊN DỊCH (Compile Error):")
        print(res.stderr.decode("utf-8", errors="ignore"))
        return False
    print("[✓] Biên dịch thành công!")
    return True

def normalize_output(text):
    return "\n".join([line.strip() for line in text.strip().splitlines() if line.strip()])

def run_testcase(test_num):
    # Map đúng với định dạng file sinh ra từ tool C++ (test01.inp, test02.inp...)
    test_str = f"{test_num:02d}"
    in_path = os.path.join(TESTS_DIR, f"test{test_str}.inp")
    out_path = os.path.join(TESTS_DIR, f"test{test_str}.out")
    
    if not os.path.exists(in_path) or not os.path.exists(out_path):
        return "MISSING", 0

    with open(in_path, "r") as f_in, open(out_path, "r") as f_out:
        expected_output = normalize_output(f_out.read())
        
        start_time = time.time()
        try:
            # Xử lý lệnh chạy tương thích đa nền tảng
            run_cmd = [EXE_NAME] if platform.system() != "Windows" else [f".\\{EXE_NAME}"]
            
            # Giới hạn thời gian chạy 1.0 giây
            res = subprocess.run(
                run_cmd, 
                stdin=f_in, 
                stdout=subprocess.PIPE, 
                stderr=subprocess.PIPE,
                timeout=1.0
            )
            runtime = (time.time() - start_time) * 1000
            
            if res.returncode != 0:
                return "RTE", runtime 
                
            student_output = normalize_output(res.stdout.decode("utf-8", errors="ignore"))
            
            if student_output == expected_output:
                return "AC", runtime 
            else:
                return "WA", runtime 
                
        except subprocess.TimeoutExpired:
            return "TLE", 1000.0 

def main():
    if len(sys.argv) < 2:
        print("Cách dùng: python tester.py <file_code_cua_hoc_sinh.cpp>")
        return
        
    cpp_file = sys.argv[1]
    
    # Check xem file code có tồn tại không trước khi compile
    if not os.path.exists(cpp_file):
        print(f"[!] Không tìm thấy file: {cpp_file}")
        return
        
    if not compile_cpp(cpp_file):
        return

    subtask1_passed = 0 # 12 test (30đ)
    subtask2_passed = 0 # 12 test (30đ)
    subtask3_passed = 0 # 16 test (40đ)

    print("\n" + "="*60)
    print("      CHẤM ĐIỂM: BÀI 1 - NĂNG LƯỢNG MA THUẬT (ĐỀ 08)")
    print("="*60)

    for t in range(1, TOTAL_TESTS + 1):
        status, runtime = run_testcase(t)
        
        if status == "MISSING":
            print(f"Test {t:02d}: [⚠️ THIẾU FILE TEST]")
            continue
            
        if status == "AC":
            icon = "✓ AC "
            if t <= 12: subtask1_passed += 1
            elif t <= 24: subtask2_passed += 1
            else: subtask3_passed += 1
        elif status == "WA": icon = "✗ WA "
        elif status == "TLE": icon = "⏳ TLE"
        else: icon = "💥 RTE"

        print(f"Test {t:02d}: [{icon}] | Thời gian: {runtime:.1f} ms")

    # Dọn dẹp file thực thi sau khi chấm xong
    if os.path.exists(EXE_NAME):
        os.remove(EXE_NAME)

    # Tính điểm chuẩn theo barem
    score_sub1 = (subtask1_passed / 12) * 30.0
    score_sub2 = (subtask2_passed / 12) * 30.0
    score_sub3 = (subtask3_passed / 16) * 40.0
    total_score = score_sub1 + score_sub2 + score_sub3

    print("="*60)
    print(f"Subtask 1 (30% - Q<=100, R<=1000)      : {subtask1_passed}/12 test -> {score_sub1:.1f} đ")
    print(f"Subtask 2 (30% - Q<=10^5, R<=10000)    : {subtask2_passed}/12 test -> {score_sub2:.1f} đ")
    print(f"Subtask 3 (40% - Q<=10^5, R<=10^6)     : {subtask3_passed}/16 test -> {score_sub3:.1f} đ")
    print(f"👉 TỔNG ĐIỂM: {total_score:.1f} / 100.0")
    print("="*60)

if __name__ == "__main__":
    main()