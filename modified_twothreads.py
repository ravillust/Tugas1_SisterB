import threading
import queue
import time
import os

data_queue = queue.Queue()
SENTINEL = None
LOCK = threading.Lock()

def reader_worker_thread(filepath: str, start: int, end: int, worker_id: int):
    """
    Thread pekerja pembaca: membaca segmen file dari byte 'start' hingga 'end'.
    Memasukkan setiap baris ke dalam antrian terpusat.
    """
    lines_read = 0
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            f.seek(start)
            if start != 0:
                f.readline()  # Lewati baris yang mungkin terpotong
            
            while f.tell() < end:
                line = f.readline()
                if not line:
                    break
                data_queue.put(line.rstrip("\n"))  # Masukkan ke queue
                lines_read += 1
        
        with LOCK:
            print(f"[Reader-{worker_id}] Selesai membaca {lines_read} baris (range: {start}-{end})")
    
    except FileNotFoundError:
        with LOCK:
            print(f"[Reader-{worker_id}] File tidak ditemukan: {filepath}")
    except Exception as e:
        with LOCK:
            print(f"[Reader-{worker_id}] Error: {e}")

def display_thread():
    """
    Thread penampil: ambil data dari queue dan tampilkan.
    Sama seperti program original, tetapi data kini berasal dari multiple readers.
    """
    print("[Display] Siap menampilkan data dari antrian...")
    count = 0
    while True:
        item = data_queue.get()  # Ambil item dari antrian
        if item is SENTINEL:  # Jika tanda selesai, keluar dari loop
            break
        # Tampilkan hanya 20 baris pertama dan terakhir untuk demo
        if count < 10 or count >= 9990:
            print(f" [{count:5d}] {item}")
        elif count == 10:
            print(f" [....] (baris 11-9989 tidak ditampilkan ...)")
        count += 1
        data_queue.task_done()  # Tandai item sebagai selesai diproses
    print(f"[Display] Selesai menampilkan data. Total baris: {count}")

if __name__ == "__main__":
    FILE = "data_besar.txt"
    
    # Buat file data uji jika belum ada
    if not os.path.exists(FILE):
        print(f"[Setup] Membuat file {FILE}...")
        with open(FILE, "w") as f:
            for i in range(1, 10001):
                f.write(f"Record-{i:05d}: data={i * i}, sqrt={i ** 0.5:.4f}\n")
        print(f"[Setup] File {FILE} berhasil dibuat (10,000 baris)\n")
    
    # ===== PROGRAM MODIFIKASI: MULTIPLE READERS + SINGLE DISPLAY =====
    
    file_size = os.path.getsize(FILE)
    num_readers = 4  # Ubah ini untuk menggunakan jumlah reader berbeda
    
    chunk_size = file_size // num_readers
    ranges = []
    for i in range(num_readers):
        start = i * chunk_size
        end = (i + 1) * chunk_size if i < num_readers - 1 else file_size
        ranges.append((start, end))
    
    print("=" * 70)
    print(f"PROGRAM MODIFIKASI: {num_readers} Reader Threads + 1 Display Thread")
    print("=" * 70)
    print(f"File: {FILE}")
    print(f"File Size: {file_size:,} bytes")
    print(f"Jumlah Reader Threads: {num_readers}")
    print(f"Chunk Size: {chunk_size:,} bytes per thread")
    print("=" * 70 + "\n")
    
    # Buat thread display
    t_display = threading.Thread(target=display_thread, name="display")
    
    # Buat thread readers yang bekerja paralel
    thread_readers = []
    for i, (start, end) in enumerate(ranges):
        t_reader = threading.Thread(
            target=reader_worker_thread,
            args=(FILE, start, end, i),
            name=f"reader-{i}"
        )
        thread_readers.append(t_reader)
    
    # Mulai menghitung waktu
    start_time = time.time()
    
    # Start all reader threads
    print("[Main] Memulai reader threads...\n")
    for t in thread_readers:
        t.start()
    
    # Start display thread
    print("[Main] Memulai display thread...\n")
    t_display.start()
    
    # Tunggu semua reader threads selesai
    for t in thread_readers:
        t.join()
    
    # Setelah semua readers selesai, kirim SENTINEL untuk memberitahu display thread
    data_queue.put(SENTINEL)
    
    # Tunggu display thread selesai
    t_display.join()
    
    end_time = time.time()
    elapsed = end_time - start_time
    
    print("\n" + "=" * 70)
    print(f"Total waktu eksekusi: {elapsed:.3f} detik")
    print("=" * 70)
