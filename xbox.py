import time
import socket
from inputs import get_gamepad, devices

class SimpleGamepadReader:
    def __init__(self, host="127.0.0.1", port=5000):
        self.buttons_state = {  # danh sách 16 nút
            'A': 0, 'B': 0, 'X': 0, 'Y': 0,
            'LB': 0, 'RB': 0, 'LT': 0, 'RT': 0,
            'Select': 0, 'Start': 0,
            'LeftStick': 0, 'RightStick': 0,
            'DPad-Up': 0, 'DPad-Down': 0,
            'DPad-Left': 0, 'DPad-Right': 0
        }
        self.analog_sticks = [0.0, 0.0, 0.0, 0.0]  # LX, LY, RX, RY
        self.host = host
        self.port = port
        self.sock = None

        self.button_mapping = {
            'BTN_SOUTH': 'A',
            'BTN_EAST': 'B', 
            'BTN_WEST': 'X',
            'BTN_NORTH': 'Y',
            'BTN_TL': 'LB',
            'BTN_TR': 'RB',
            'BTN_TL2': 'LT',
            'BTN_TR2': 'RT',
            'BTN_SELECT': 'Select',
            'BTN_START': 'Start',
            'BTN_THUMBL': 'LeftStick',
            'BTN_THUMBR': 'RightStick',
        }

    def connect_server(self, retry=5):
        for i in range(retry):
            try:
                self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                self.sock.connect((self.host, self.port))
                print(f"✅ Đã kết nối tới {self.host}:{self.port}")
                return True
            except Exception as e:
                print(f"⚠️ Kết nối thất bại ({i+1}/{retry}): {e}")
                time.sleep(1)
        self.sock = None
        return False

    def normalize_axis(self, value, max_val=32767):
        normalized = value / max_val if max_val != 0 else 0.0
        return 0.0 if abs(normalized) < 0.1 else round(normalized, 3)

    def process_events(self):
        try:
            events = get_gamepad()
            for event in events:
                # Xử lý nút nhấn
                if event.ev_type == 'Key' and event.code in self.button_mapping:
                    btn = self.button_mapping[event.code]
                    self.buttons_state[btn] = 1 if event.state == 1 else 0

                # Xử lý analog
                elif event.ev_type == 'Absolute':
                    if event.code == 'ABS_X':
                        self.analog_sticks[0] = self.normalize_axis(event.state)
                    elif event.code == 'ABS_Y':
                        self.analog_sticks[1] = self.normalize_axis(-event.state)
                    elif event.code == 'ABS_RX':
                        self.analog_sticks[2] = self.normalize_axis(event.state)
                    elif event.code == 'ABS_RY':
                        self.analog_sticks[3] = self.normalize_axis(-event.state)

                    elif event.code in ('ABS_Z', 'ABS_BRAKE'):
                        self.buttons_state['LT'] = 1 if event.state > 30 else 0
                    elif event.code in ('ABS_RZ', 'ABS_GAS'):
                        self.buttons_state['RT'] = 1 if event.state > 30 else 0

                    elif event.code == 'ABS_HAT0Y':
                        if event.state == -1:
                            self.buttons_state['DPad-Up'] = 1
                            self.buttons_state['DPad-Down'] = 0
                        elif event.state == 1:
                            self.buttons_state['DPad-Down'] = 1
                            self.buttons_state['DPad-Up'] = 0
                        else:
                            self.buttons_state['DPad-Up'] = 0
                            self.buttons_state['DPad-Down'] = 0

                    elif event.code == 'ABS_HAT0X':
                        if event.state == -1:
                            self.buttons_state['DPad-Left'] = 1
                            self.buttons_state['DPad-Right'] = 0
                        elif event.state == 1:
                            self.buttons_state['DPad-Right'] = 1
                            self.buttons_state['DPad-Left'] = 0
                        else:
                            self.buttons_state['DPad-Left'] = 0
                            self.buttons_state['DPad-Right'] = 0
        except Exception:
            pass

    def send_to_labview(self):
        if not self.sock:
            return
        try:
            # Tạo mảng 20 phần tử
            data_array = list(self.buttons_state.values()) + self.analog_sticks

            # In ra để debug
            print( data_array)

            # Gửi dạng chuỗi CSV
            message = ",".join(map(str, data_array)) + "\n"
            self.sock.sendall(message.encode("utf-8"))
        except Exception as e:
            print(f"⚠️ Lỗi gửi dữ liệu: {e}")
            self.sock = None

    def run(self):
        print("🚀 Khởi động Xbox 360 Gamepad Reader...")

        if not devices.gamepads:
            print("❌ Không tìm thấy gamepad!")
            return

        print(f"🎮 Đã kết nối: {devices.gamepads[0]}")
        
        if not self.connect_server():
            print("❌ Không thể kết nối LabVIEW, thoát...")
            return

        print("✨ Sẵn sàng! Đang gửi dữ liệu tới LabVIEW...")
        time.sleep(1)
        
        try:
            while True:
                self.process_events()
                self.send_to_labview()
                time.sleep(0.05)  # ~20Hz
        except KeyboardInterrupt:
            print("\n👋 Tạm biệt!")
        finally:
            if self.sock:
                self.sock.close()

def main():
    reader = SimpleGamepadReader()
    reader.run()

if __name__ == "__main__":
    main()
