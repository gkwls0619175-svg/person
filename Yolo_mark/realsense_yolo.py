#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32
import cv2
import pyrealsense2 as rs
import numpy as np
from ultralytics import YOLO

class YoloMarkNode(Node):
    def __init__(self):
        super().__init__('yolo_mark_node')
        # 'person_dist'라는 채널로 거리 정보를 보냄
        self.publisher_ = self.create_publisher(Float32, 'person_dist', 10)
        
        # RealSense 및 YOLO 설정 (하진님 기존 코드)
        self.pipeline = rs.pipeline()
        config = rs.config()
        config.enable_stream(rs.stream.color, 640, 480, rs.format.bgr8, 30)
        config.enable_stream(rs.stream.depth, 640, 480, rs.format.z16, 30)
        self.pipeline.start(config)
        self.align = rs.align(rs.stream.color)
        self.model = YOLO('/home/cho-hajin/Yolo_mark/best.pt')
        
        # 1초에 30번 실행 (30FPS)
        self.timer = self.create_timer(1/30, self.process_frame)
        self.get_logger().info("YOLO 인식 노드가 시작되었습니다.")
       

    def process_frame(self):
        frames = self.pipeline.wait_for_frames()
        aligned_frames = self.align.process(frames)
        color_frame = aligned_frames.get_color_frame()
        depth_frame = aligned_frames.get_depth_frame()

        if not color_frame or not depth_frame: return

        img = np.asanyarray(color_frame.get_data())
        results = self.model(img, verbose=False)

        for r in results:
            for box in r.boxes:
                class_id = int(box.cls[0])
                conf = float(box.conf[0])
                
                # [하진님의 핵심 조건] 사람(ID 2) + 정확도 90% 이상
                if class_id == 2 and conf >= 0.9:
                    x1, y1, x2, y2 = map(int, box.xyxy[0])
                    cx, cy = (x1 + x2) // 2, (y1 + y2) // 2
                    dist_m = depth_frame.get_distance(cx, cy)

                    # 데이터를 봉투에 담아 전송
                    msg = Float32()
                    msg.data = float(dist_m)
                    self.publisher_.publish(msg) 

        # (선택 사항) 화면 확인이 필요 없다면 아래 두 줄은 주석 처리해도 됩니다.
        cv2.imshow("YOLO Mark Detection", img)
        cv2.waitKey(1)

def main(args=None):
    rclpy.init(args=args)
    node = YoloMarkNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        # 이 부분이 71번 라인 근처일 겁니다. 
        # 모든 들여쓰기를 '스페이스 4칸'으로 통일해 주세요.
        node.pipeline.stop()
        cv2.destroyAllWindows()
        node.destroy_node()
        rclpy.shutdown()
if __name__ == '__main__':
    main()
