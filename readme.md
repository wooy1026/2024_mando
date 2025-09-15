# 2024 만도대회 주행코드
## joy.py
- 조이스틱 주행을 위한 수동 주행값 퍼블리시 코드
    ### 주요 입력값
    - /joy (조이스틱 패키지를 통한 입력값)
    - /main_cmd_joy (수동주행 컨트롤 토글)
    ### 주요 출력값
    - /cmd_vel_steer (최종 주행 출력값)

## main.py
- 미션 주행을 위한 메인 컨트롤 코드
    ### 주요입력값
    - /joy (조이스택 패키지를 통한 입력값)
    - /utm_x_topic (현재 차량의 UTX_X 좌표값)
    - /utm_y_topic (현재 차량의 UTX_Y 좌표값)
    - /TP_done (T주차 완료 토글)
    - /PP_done (평행주차 완료 토글)
    - /red_detected (신호등 빨간불 감지 토글)
    - /obstacle_detected (장애물 감지 토글)
    - /stop_line_detected (정지선 감지 토글)
    - /csv_n_done (몇번째 주행경로가 끝났는지에 대한 n값)

    ### 주요출력값
    - /main_cmd_joy (수동주행 컨트롤 토글)
    - /main_cmd_way (자율주행 컨트롤 토글)
    - /main_cmd_way_num (현재 주행 경로)
    - /main_cmd_T_parking (T 주차 시작 명령)
    - /main_cmd_P_parking (P 주차 시작 명령)
    - /main_cmd_stop (정지 명령)


## make_csv.py
- 주행경로 수동 생성을 위한 코드
    ### 주요입력값
    - /joy (조이스택 패키지를 통한 입력값)
    - /utm_x_topic (현재 차량의 UTX_X 좌표값)
    - /utm_y_topic (현재 차량의 UTX_Y 좌표값)
    ### 주요출력값
    - 토픽 출력 안함
    - 코드상의 지정된 경로로 CSV 저장(현재는 코드를 실행시킨 위치에서 저장)

## obstacle.py
- 장애물 감지 코드
    ### 주요입력값
    - /scan (라이다 센서값)
    ### 주요출력값
    - /obstacle_detected (장애물 감지됨 토글)

## p_parking.py
- 평행주차를 위한 코드
    ### 주요입력값
    - /main_cmd_P_parking (P 주차 시작 명령)
    ### 주요출력값
    - cmd_vel_steer (최종 주행 출력값)
    - /PP_done (평행주차 완료 토글)

## t_parking.py
- T주차를 위한 코드
    ### 주요입력값
    - /main_cmd_T_parking (T 주차 시작 명령)
    ### 주요출력값
    - cmd_vel_steer (최종 주행 출력값)
    - /TP_done (T주차 완료 토글)

## stop.py
- 정지를 위한 코드
    ### 주요입력값
    - /main_cmd_stop (정지 명령)
    ### 주요출력값
    - cmd_vel_steer (최종 주행 출력값)

## traffic.py 
- 신호등 감지를 위한 코드
    ### 주요 입력값
    - /camera1/usb_cam1/image_raw (카메라 이미지)
    ### 주요 출력값
    - /red_detected (신호등 빨간불 감지 토글)

## way.py
- GPS기반 자율주행 코드
    ### 주요 입력값
    - /main_cmd_way (자율주행 컨트롤 토글)
    - /utm_x_topic (현재 차량의 UTX_X 좌표값)
    - /utm_y_topic (현재 차량의 UTX_Y 좌표값)
    - /gps_heading_topic (현재 차량의 헤딩 값)
    - /main_cmd_way_num (현재 주행 경로)
    ### 주요 출력값
    - /cmd_vel_steer (최종 주행 출력값)
    - /csv_n_done (몇번째 주행경로가 끝났는지에 대한 n값)

## white_line.py
- 정지선 인식 코드
    ### 주요 입력값
    - /camera2/usb_cam2/image_raw (카메라 이미지)
    ### 주요 출력값
    - /stop_line_detected (정지선 감지 토글)