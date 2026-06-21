import sys
import threading
import queue
from PySide6.QtWidgets import (QApplication, QMainWindow, QLabel, 
                             QPushButton, QVBoxLayout, QWidget)
from PySide6.QtCore import QTimer, Signal, QObject,Qt

# 创建信号类用于线程间通信
class Communicator(QObject):
    update_signal = Signal(str)
    quit_signal = Signal()

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("99")
        #self.setGeometry(100, 100, 400, 200)
        
        # 创建中心部件和布局
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)
        
        # 创建显示文本的标签
        self.label = QLabel("hi")
        self.label.setWordWrap(True)
        font = self.label.font()
        font.setPointSize(60)
        self.label.setFont(font)
        layout.addWidget(self.label, alignment=Qt.AlignCenter)
        
        # 创建退出按钮
        self.exit_btn = QPushButton("退出")
        self.exit_btn.clicked.connect(self.quit_program)
        layout.addWidget(self.exit_btn)
        
        # 创建通信器
        self.communicator = Communicator()
        self.communicator.update_signal.connect(self.update_label)
        self.communicator.quit_signal.connect(self.quit_program)
        
        # 创建消息队列
        self.queue = queue.Queue()
        self.running = True
        
        # 启动命令行输入监听线程
        self.cli_thread = threading.Thread(target=self.listen_cli_input, daemon=True)
        self.cli_thread.start()
        
        # 设置定时器检查队列
        self.timer = QTimer()
        self.timer.timeout.connect(self.check_queue)
        self.timer.start(100)  # 每100毫秒检查一次队列
    
    def listen_cli_input(self):
        """监听命令行输入"""
        print("请输入要显示的文字（输入'quit'退出程序）：")
        while self.running:
            try:
                user_input = input()
                if user_input.lower() == 'quit':
                    self.communicator.quit_signal.emit()
                    break
                self.queue.put(user_input)
            except EOFError:
                break
            except Exception as e:
                print(f"输入错误: {e}")
    
    def check_queue(self):
        """检查消息队列并发送更新信号"""
        if not self.running:
            return
            
        try:
            while not self.queue.empty():
                message = self.queue.get_nowait()
                self.communicator.update_signal.emit(message)
                self.queue.task_done()
        except queue.Empty:
            pass
        except Exception as e:
            print(f"处理消息错误: {e}")
    
    def update_label(self, text):
        """更新标签文本"""
        self.label.setText(text)
    
    def quit_program(self):
        """退出程序"""
        self.running = False
        self.timer.stop()
        self.close()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())