#!/usr/bin/env python
# -*- coding: utf-8 -*-

import sys
import os
import rospy
import cv2
import numpy as np
from sensor_msgs.msg import Image  
from cv_bridge import CvBridge, CvBridgeError 
from std_msgs.msg import String, Bool
from geometry_msgs.msg import Twist

class ImageProcessor:
    def __init__(self):
        rospy.init_node("White_line")

        rospy.Subscriber("/camera2/usb_cam2/image_raw", Image, self.cam_CB)

        self.stop_pub = rospy.Publisher('/stop_line_detected', Bool, queue_size=10)
        
        self.bridge = CvBridge()
        self.img_msg = None
        self.cam_flag = False

        self.stop_line_detected = False 

        ## 트랙바 초기화 ### 
        self.L_H_Value = 0
        self.L_S_Value = 0
        self.L_V_Value = 204
        self.U_H_Value = 255
        self.U_S_Value = 63
        self.U_V_Value = 255

        #카운트 초기화
        self.cross_count = 0 
        self.none_count = 0
        self.true_count = 0

        ### 정지선 카운트 초기화하는 부분 ### 
        self.stopline_count = 0 
        self.true_limit = 500 # True 카운트 제한 (4초정도)

        sys.stderr = open(os.devnull, 'w')

    def cam_CB(self, msg):
        try:
            cv_img = self.bridge.imgmsg_to_cv2(msg, "bgr8") 
            self.img_msg = cv_img  
            self.cam_flag = True
        except CvBridgeError as e:
            self.cam_flag = False

    def check_stop_line(self):
        '''

        정지선 검출된 경우, True와 False를 발행하는 로직
        일정 회수 True를 발행 한 후 일정 횟수만큼 False로 전환하고 해당 노드를 탈출할려고 함.

        '''
        if self.true_count < self.true_limit:
            # True 발행
            self.stop_pub.publish(True)
            self.true_count += 1
            print("True 발행")
        else:
            self.stop_pub.publish(False)
            print("false, 작업 완료, 노드 종료.")
            rospy.signal_shutdown("정지선 감지 작업 완료")
        
    def run(self):
        if self.cam_flag: 
            cv_img = self.img_msg
            
            frame = cv2.resize(cv_img, (640, 480))

            blurred_frame = cv2.GaussianBlur(frame, (7, 7), 0)

            #### 버드뷰 영역 ####
            '''
            src_points = np.float32([(168, 139), (41, 365), (438, 143), (575, 360)])
            dst_points = np.float32([(0, 0), (0, 480), (640, 0), (640, 480)])
            matrix = cv2.getPerspectiveTransform(src_points, dst_points)
            transformed_frame = cv2.warpPerspective(blurred_frame, matrix, (640, 480))
            '''

            height , width = blurred_frame.shape[0:2]
            roi = blurred_frame[300:height,0:width]

            roi_hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
            
            # 고정된 HSV 값 사용
            lower_white = np.array([self.L_H_Value, self.L_S_Value, self.L_V_Value])
            upper_white = np.array([self.U_H_Value, self.U_S_Value, self.U_V_Value])
            white_mask = cv2.inRange(roi_hsv, lower_white, upper_white)

            kernel = np.ones((5, 5), np.uint8)
            closed_mask = cv2.morphologyEx(white_mask, cv2.MORPH_CLOSE, kernel)

            _, contours, hierarchy = cv2.findContours(closed_mask, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
            # 컨투어 필터링 1차 : 면적
            contours = [cnt for cnt in contours if cv2.contourArea(cnt) > 3000]
            # 컨투어가 미검출인 경우
            if not contours:
                self.none_count += 1
                self.cross_count = 0
                self.stopline_count = 0
                if self.none_count >= 2:  # 일정 프레임 이상 컨투어가 없을 때만 False 발행
                    self.stop_pub.publish(False)
                    print("정지선 미검출: False 발행")
            else:
                self.none_count = 0

            # 컨투어가 검출이 된 경우 
            for contour in contours:
                try:
                    epsilon = 0.01 * cv2.arcLength(contour, True)
                    approx = cv2.approxPolyDP(contour, epsilon, True)

                    x, y, w, h = cv2.boundingRect(approx) 
                    aspect_ratio = w / float(h) 
                    print("ratio :", aspect_ratio)
                    # 컨투어 필터링 2차 : 가로 세로 비율
                    if aspect_ratio > 4:
                        if len(contours) >= 1:
                            # 컨투어 3개 이상인 경우 : 횡단보도 
                            if len(contours) >= 3:
                                self.cross_count += 1
                                if self.cross_count >= 2:
                                    print("교차로 검출: False 발행")
                                    self.stop_pub.publish(False)
                                    self.cross_count = 0  # 카운터 리셋
                                continue

                            # 컨투어 1개인 경우 : 정지선
                            if len(contours) == 1:
                                self.check_stop_line()
                                color = (0, 255, 0)
                                contour_copy = contour.copy()
                                contour_copy[:,:,1] += 300 
                                cv2.drawContours(frame, [contour_copy], -1, color, 2)
                                cv2.putText(frame, "Stop_Line", (320, 400), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                                # cv2.drawContours(roi, contours, -1, color, 2)

                    # 컨투어 검출, No ratio인 경우
                    elif aspect_ratio <= 4:
                        print("정지선 미검출: False 발행")
                        self.none_count += 1
                        if self.none_count >= 2:
                            self.stop_pub.publish(False)
                            self.none_count = 0  # 카운터 리셋

                except Exception as e:
                    print("Error processing contour:", e)
                    continue
                        
            cv2.imshow("Result", frame) 
            cv2.imshow("mask", closed_mask)
            cv2.imshow("bird_roi",roi)  
            cv2.waitKey(1)

def main():
    try:
        image_processor = ImageProcessor()
        while not rospy.is_shutdown():
            image_processor.run()
    except KeyboardInterrupt:
        print("Shutting down")
        cv2.destroyAllWindows()

if __name__ == "__main__":
    main()