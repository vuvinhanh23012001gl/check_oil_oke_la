import threading
import time
from enum import Enum

class ModeState(Enum):
    NORMOL = 0
    PAUSE = 1  # pause khi nhan dung
    STOP = 2   # Stop khi nhan stop
    WAIT_AUTO = 3
    AUTO = 4   

class Manager_STM32:
    def __init__(self):
        
        self.lock = threading.Lock()

        self.led_out_red = None
        self.led_out_blue = None
        self.led_out_yellow = None
        self.led_out_btn_reset = None
        self.buzzer_out = None

        self.btn_inp_start = None
        self.btn_inp_reset = None
        self.btn_inp_stop = None
        self.sensor_safety = None
        self.sensor_left_distance = None
        self.sensor_right_distance = None
        
        self.device_run = False # xet dieu kien mau co dang chay hay khong
        self.lock_device_run = threading.Lock()
        
        self.status_current = ModeState.NORMOL
        self.lock_status = threading.Lock()
        
        
        self.allow_open_thread = False
        self.thread = None
        
        self.allow_go_to_org =  False
        self.are_staying_org = False
        self.thread_handl_request_stm32()
        
    def set_status(self, value):
        with self.lock_status:
            self.status_current = value

    def get_status(self):
        with self.lock_status:
            return self.status_current
    def set_device_run(self, value):
        with self.lock_device_run:
            self.device_run = value

    def get_device_run(self):
        with self.lock_device_run:
            return self.device_run
    # ==== SET ====
    def set_state(self, name, value):
        with self.lock:
            setattr(self, name, value)

    # ==== GET ====
    def get_all_states(self):
        with self.lock:
            return {
                "btn_inp_start": self.btn_inp_start,
                "btn_inp_reset": self.btn_inp_reset,
                "btn_inp_stop": self.btn_inp_stop,
                "sensor_safety": self.sensor_safety,
                "sensor_left_distance": self.sensor_left_distance,
                "sensor_right_distance": self.sensor_right_distance
            }

    def init(self):
        self.btn_inp_start = 0
        self.btn_inp_reset = 0
        self.btn_inp_stop = 1
        self.sensor_safety = 1
        self.sensor_left_distance = 0
        self.sensor_right_distance = 0
    def show_states(self):
        def fmt(value):
            if value is None:
                return "None"
            return "BAT" if value == 1 else "TẮT"

        print("--------------- TRẠNG THÁI OUT ---------------")
        print(f"LED ĐỎ      : {fmt(self.led_out_red)}")
        print(f"LED XANH    : {fmt(self.led_out_blue)}")
        print(f"LED VÀNG    : {fmt(self.led_out_yellow)}")
        print(f"BUZZER      : {fmt(self.buzzer_out)}")
        print("------------------------------------------------")
    def thread_handl_request_stm32(self):
        self.allow_open_thread = True        
        self.thread = threading.Thread(target=self._handler_request_stm32, daemon=True)
        self.thread.start()

    def _handler_request_stm32(self):
        while self.allow_open_thread:
            self.print_active_status()
            time.sleep(1)

    def stop_thread_handler_stm32(self):
        self.allow_open_thread = False
        if self.thread and self.thread.is_alive():
            self.thread.join(timeout=2)
    def print_active_status(self):
        if self.btn_inp_stop == 0:
            if(self.get_status() != ModeState.STOP):
                print("Nhấn nút Stop active ")
                self.handler_stop()
                self.set_status(ModeState.STOP)
            return
        elif  self.sensor_safety  == 0 and self.device_run:
            # print("Cảm biến an toàn chạm active")
            if(self.get_status() != ModeState.PAUSE):
                print("Cảm biến an toàn chạm active")
                self.pause_sensor_safety()
                self.set_status(ModeState.PAUSE)
        if  self.btn_inp_stop == 1 and self.get_status() == ModeState.STOP and self.btn_inp_reset and not self.allow_go_to_org :
            self.allow_go_to_org = True
            print("Nhấn Reset xử lý dừng stop khẩn cấp")
            self.stop_processing_complete()
            return
        if self.allow_go_to_org and self.btn_inp_start:
            self.allow_go_to_org = False
            print("Xử lý Stop dừng khẩn cấp")
            self.press_start_stop_processing_complete()
            print("while Chờ tín hiệu về gốc xong thì xet ve waint auto ")
            self.are_staying_org = 1
            print("set biến self.are_staying_org lên 1 về gốc",self.are_staying_org )
            self.set_status(ModeState.WAIT_AUTO)
            return 
        
        if  self.get_status() == ModeState.WAIT_AUTO and self.are_staying_org:
            if(self.sensor_left_distance and self.sensor_right_distance):
                print("Sản phẩm đã được đặt vào")
                if self.btn_inp_start:
                    print("Vao che do auto")
            else:
                print("Sản phẩm chưa được đặt vào dat san pham vao va nhan start")
            return
        
        if (self.get_status() == ModeState.NORMOL) and self.btn_inp_start:
            print("Thuc hien ve goc")
            print("while Chờ tín hiệu về gốc xong thì xet ve waint auto ")
            self.set_status(ModeState.WAIT_AUTO)
            self.are_staying_org = 1
            
        if (self.get_status() == ModeState.NORMOL) and not self.btn_inp_start:
            print("Chờ nhấn Start")

     
       

        # if  self.sensor_right_distance  == 1 :
        #     print("Cảm biến có phải active ")
        # if  self.sensor_left_distance  == 1:
        #     print("Cảm biến có trái active") 
        # if self.btn_inp_start == 1:
        #     print("Nhấn nút Start active ")
        # if self.btn_inp_reset == 1:
        #     print("Nhấn nút reset active")
            

    def handler_stop(self):
        print("Đang dừng khẩn cấp")
        self.led_out_red = 1
        self.led_out_blue = 0
        self.led_out_yellow = 0
        self.buzzer_out = 1
        
        # Gui lenh nhap nhay led
        self.btn_inp_reset = 1
        self.btn_inp_reset = 0
        print("Vàng nhấp nháy")
        self.show_states()
   
        
        
        
        
        
        
    def pause_sensor_safety(self):
        print("Đang tạm dừng vì chạm cảm biến an toàn")
        print("Nhấp nháy đèn xanh vàng")
        print("Hiển thị lỗi cảm biến an toàn")

    def is_comming_org(self):
        print("Vào về gốc")
        print("Gửi lệnh về gốc")
        print("đang về gốc")
        
    def waint_auto(self):
        print("Vào Chờ tự động")
        print("Gửi lệnh đèn xanh nhấp nháy")
        print("Hiển thị chờ tự động")
        
    def mode_auto(self):
        
        self.led_out_red = 0
        self.led_out_blue = 1
        self.led_out_yellow = 0
        self.buzzer_out = 0
    
        print("Vào Chờ tự động")
        print("Gửi lệnh đèn xanh nhấp nháy")
        print("Hiển thị chờ tự động")
        
    def stop_processing_complete(self):
        self.led_out_red = 0
        self.led_out_blue = 0
        self.led_out_yellow = 0
        self.led_out_btn_reset= 0
        print("tắt tất cả các đèn đi để xử lý sau khi nhấn reset đợi nhấn start")
        
    def press_start_stop_processing_complete(self):
        self.led_out_red = 0
        self.led_out_blue = 1
        self.led_out_yellow = 0
        self.led_out_btn_reset= 0
        print("chế độ đang về gốc")
        

        
        

        
        
        
        

        