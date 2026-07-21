import cv2
#anhtoaneadadadadit
# Đường dẫn video của bạn
video_path = r"D:\Doan2\hinhthap_top.mp4"
cap = cv2.VideoCapture(video_path)

if not cap.isOpened():
    print("Không thể mở video. Hãy kiểm tra đường dẫn.")
    exit()

fps_goc = cap.get(cv2.CAP_PROP_FPS)
total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

print(f"Video gốc: {total_frames} frame, {fps_goc:.2f} fps, thời lượng {total_frames/fps_goc:.1f}s")

# --- Hệ số tua nhanh ---
speed_factor = 20

# --- Khởi tạo VideoWriter (giữ nguyên fps gốc để phát ra video mượt) ---
output_filename = 'hinhthap_top_output_20x.mp4'
fourcc = cv2.VideoWriter_fourcc(*'mp4v')
out = cv2.VideoWriter(output_filename, fourcc, fps_goc, (w, h))

frame_idx = 0
saved_count = 0

print(f"Đang xử lý tua nhanh {speed_factor} lần...")

while True:
    ret, frame = cap.read()
    if not ret:
        break

    # Cứ mỗi "speed_factor" frame gốc thì giữ lại 1 frame -> tua nhanh gấp speed_factor lần
    if frame_idx % speed_factor == 0:
        out.write(frame)
        saved_count += 1

    frame_idx += 1

out.release()
cap.release()

print("\n--- HOÀN THÀNH! ---")
print(f"Đã xử lý {frame_idx} frame gốc -> {saved_count} frame trong video output.")
print(f"Video tua nhanh {speed_factor} lần đã lưu tại: {output_filename}")
