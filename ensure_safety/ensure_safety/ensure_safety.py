#!/usr/bin/env python3
import rclpy
from rclpy.node import Node # <--- 이 줄이 없어서 에러가 난 거예요!
from std_msgs.msg import Float32
import time

class EnsureSafetyNode(Node):
    def __init__(self):
        super().__init__('ensure_safety')
        self.subscription = self.create_subscription(Float32, 'person_dist', self.callback, 10)
        
        # [추가] 0.1초마다 스스로 상태를 체크하는 타이머
        self.timer = self.create_timer(0.1, self.check_logic)
        
        self.state = "MOVING"
        self.stop_time = 0
        self.last_dist = -1.0  # 마지막으로 받은 거리 저장용
        self.last_update_time = 0 # 마지막 데이터 수신 시각

    def callback(self, msg):
        # 메시지가 올 때마다 거리와 시간을 업데이트
        self.last_dist = msg.data
        self.last_update_time = time.time()

        # 이동 중에 사람 발견 시 즉시 정지 (이건 여기서 하는 게 빠름)
        if self.state == "MOVING" and 0.0 < self.last_dist <= 3.0:
            self.get_logger().warn(f"!!! 보행자 감지({self.last_dist:.2f}m). 정지합니다 !!!")
            self.state = "STOPPED"
            self.stop_time = time.time()

    def check_logic(self):
        # 데이터가 0.5초 이상 안 들어오면 사람이 사라진 것으로 간주
        if time.time() - self.last_update_time > 0.5:
            self.last_dist = -1.0

        # 정지 상태에서 7초가 지났을 때의 판단
        if self.state == "STOPPED":
            elapsed = time.time() - self.stop_time
            if elapsed >= 7.0:
                # 사람이 멀리 있거나(-1.0 포함) 아예 안 보일 때
                if self.last_dist > 3.0 or self.last_dist < 0:
                    self.get_logger().info("✅ 안전 확보됨. 다시 이동합니다.")
                    self.state = "MOVING"
                else:
                    # 아직 사람이 앞에 있는 경우 (0.1초마다 찍히면 시끄러우니까 1초마다 출력)
                    self.get_logger().info(f"대기 중... (거리: {self.last_dist:.2f}m)", once=True)
def main(args=None):
    rclpy.init(args=args)
    node = EnsureSafetyNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
