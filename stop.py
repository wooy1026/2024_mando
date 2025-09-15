#!/usr/bin/env python
# -*- coding:utf-8 -*-

import rospy
from geometry_msgs.msg import Twist
from std_msgs.msg import Bool

class StopController:
    def __init__(self):
        rospy.init_node('Stop_controller')

        # 정지 토픽을 발행할 Publisher 설정
        self.drive_pub = rospy.Publisher('/cmd_vel_steer', Twist, queue_size=10)
        # 정지 명령 상태 변수 초기화
        self.stop_command = False
        rospy.Subscriber('/main_cmd_stop', Bool, self.stop_callback)
        rospy.Timer(rospy.Duration(0.05), self.control_loop)

    def stop_callback(self, data):
        self.stop_command = data.data

    def control_loop(self, event):
        """정지 제어 반복문"""
        drive = Twist()
        drive.linear.x = 0.0
        drive.angular.z = 0.0

        if self.stop_command:
            self.drive_pub.publish(drive)
            rospy.loginfo("정지 명령 실행")

        else:
            rospy.loginfo("주행 중")
            
if __name__ == '__main__':
    try:
        StopController()
        rospy.spin()
    except rospy.ROSInterruptException:
        pass
