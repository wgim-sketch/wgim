# !/usr/bin/env python

import socket
import deu_astar_route_planning as deu_astar
import logging
import sys
import signal

from deu_astar_route_planning import DeuAStarRoutePlanning
from PIL import Image
from global_constants import OBSTACLE_COLOR
import quadtree
import numpy as np


def signal_handler(signal_, frame):
    """
    리눅스에서 Ctrl-C에 의한 종료 지원 핸들러.
    :param signal_:
    :param frame:
    :return:
    """
    logging.info('signal %d pressed...', signal_)
    sys.exit(0)


class RouteServer:
    SERVER_IP = "localhost"
    # SERVER_IP = "seps9.deu.ac.kr"
    SERVER_PORT = 9600
    SERVER_ADDRESS = (SERVER_IP, SERVER_PORT)
    MAX_RECV_LENGTH = 2048
    ORIG_MAP_SIZE = 1434  # max{W, H}

    def __init__(self):
        logging.info('RouteServer: __init__() called...')
        self.rp = deu_astar.DeuAStarRoutePlanning(RouteServer.ORIG_MAP_SIZE, RouteServer.ORIG_MAP_SIZE)
        self.rp.minimal_init_for_test()
        self.client_sock = None

    def main_loop(self):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.bind(RouteServer.SERVER_ADDRESS)
            s.listen()
            terminated = False
            logging.info('RouteServer: binding completed...')

            while not terminated:
                logging.info('\nRouteServer: waiting for a message...')
                self.client_sock, _ = s.accept()
                with self.client_sock as cs:
                    data = ""
                    try:  # LJM 191021 - 예외 처리 추가
                        data = str(cs.recv(RouteServer.MAX_RECV_LENGTH).strip(), 'UTF-8)')
                    except Exception as ex:
                        logging.error('수신 예외 발생: %s (다시 클라이언트 연결 기다림)', ex)
                        continue
                    logging.info('recv data = %s', data)
                    if data == 'test case 01':
                        self.__test_case01(cs)
                    elif data == 'quit_by_LJM**':
                        terminated = True
                        cs.sendall(bytes('The server will be terminated soon...', 'UTF-8'))
                    elif data.startswith('PathRequest '):
                        self.__path_request(data)
                    elif data.startswith("Obstacle"):
                        self.__process_obstacles_requests(data)
                    elif data.startswith("ListRequest"):
                        self.__list_request(data)
                    else:
                        error_message = 'ERR (Unknown request: %s)' % data
                        logging.warning(error_message)
                        cs.sendall(bytes(error_message, 'UTF-8'))
            print('terminated...')
            s.close()

    def __list_request(self, data):
        """
        ListRequest [robot | obstacle] \r\n
        2020.03.09 추가
        :param data: 클라이언트에서 보낸 패킷
        :return:
        """
        logging.info(data)
        words = data.split()
        type_ = words[1]
        response = "ListResponse %s " % type_
        if type_ == "obstacle":
            response += self.rp.get_obstacle_list()
        else:
            logging.debug('self.rp.robot_ids = %s', self.rp.quadtree_route_path.keys())
            response += self.rp.get_robot_list()
        logging.info(response)
        self.client_sock.sendall(bytes(response, 'UTF-8'))

    def __path_request(self, data):
        logging.info(data)
        words = data.split()
        response = "PathResponse id %s " % words[2]  # 191107 LJM -modified
        try:
            id_ = words[2]
            radius = int(words[4])
            self.rp.robot_id.set(id_)  # 200219 LJM: 경로 계산때문에 추가함.
            DeuAStarRoutePlanning.set_additional_weight(radius)  # 200217 LJM: 로봇 크기 반영
            src_x, src_y = int(words[6]), int(words[7])
            dst_x, dst_y = int(words[9]), int(words[10])
            src_passable = self.rp.is_far_enough_to_obstacles((src_x, src_y))
            dst_passable = self.rp.is_far_enough_to_obstacles((dst_x, dst_y))
            src_in_range = self.rp.is_valid_in_real_map((src_x, src_y))
            dst_in_range = self.rp.is_valid_in_real_map((dst_x, dst_y))
            same_src_dst = (src_x, src_y) == (dst_x, dst_y)
            if src_passable and dst_passable and src_in_range and dst_in_range and not same_src_dst:
                quad_coor = self.rp.find_path_in_quadtree_map((src_x, src_y), (dst_x, dst_y), id_)
                if quad_coor is None:
                    response += "ERR ( No Route )"
                else:
                    logging.info('path length = %d', len(quad_coor))
                    self.rp.quadtree_route_path.clear()  # 200218 LJM: 하나의 로봇에 대해서만 경로 구하므로 이전 경로는 삭제
                    self.rp.quadtree_route_path[id_] = quad_coor  # 200218 LJM: 로봇의 경로를 저장하는 자료구조
                    response += "uncompressed "
                    old_x = old_y = -1
                    for x, y in quad_coor:
                        if not x == old_x or not y == old_y:  # 중복 좌표 제거
                            response += str(int(x)) + ' ' + str(int(y)) + ' '
                        old_x, old_y = x, y
            else:
                response += "ERR ("
                if not src_passable:
                    response += " SRC not passable "
                if not dst_passable:
                    response += " DST not passable "
                if not src_in_range:
                    response += " SRC invalid coordinate "
                if not dst_in_range:
                    response += " DST invalid coordinate "
                if same_src_dst:
                    response += " SRC equal to DST "
                response += ")"
        except Exception as ve:
            response += "ERR (" + str(ve) + ")"
        logging.info(response)
        self.client_sock.sendall(bytes(response, 'UTF-8'))

    def __process_obstacles_requests(self, data):
        logging.info(data)
        words = data.split()
        response = ""
        index_error = False
        obstacle_id = ""
        try:
            obstacle_id = words[2] if words[1].lower() == "id" else "NO_ID"
            x1, y1 = int(words[3]), int(words[4])
            x2, y2 = int(words[5]), int(words[6])
        except IndexError as ie:
            response = "ObstacleRegisterResponse " if words[0] == "ObstacleRegisterRequest" \
                else "ObstacleDeleteResponse "
            response += "id %s " % obstacle_id
            response += "ERR 좌표값 부족"
            logging.error("request(%s), response(%s)", data, response)
            self.client_sock.sendall(bytes(response, 'UTF-8'))
            return

        if words[0] == "ObstacleRegisterRequest":
            response = "ObstacleRegisterResponse id %s " % obstacle_id
            try:
                index = self.rp.obstacle_ids.index(obstacle_id)
                logging.info("임시 장애물 %s 이미 등록되어 있음", obstacle_id)
                # 이미 있는 장애물이므로 등록 안 됨
                response += "ERR 이미 등록된 임시 장애물"
            except ValueError:
                # DONE - 아직 등록되지 않은 임시장애물이므로 등록해야 함.
                logging.info("임시 장애물 %s 등록", obstacle_id)
                self.rp.add_obstacle_by_id(obstacle_id, x1, y1, x2, y2)
                response += "OK"
        elif words[0] == "ObstacleDeleteRequest":
            response = "ObstacleDeleteResponse id %s " % obstacle_id
            try:
                index = self.rp.obstacle_ids.index(obstacle_id)
                logging.info("등록되어 있는 임시 장애물 %s 삭제해야 함", obstacle_id)
                # DONE - 이미 있는 장애물이므로 삭제한 후 결과 메시지 전송
                self.rp.delete_obstacle_by_id(obstacle_id, x1, y1, x2, y2)
                response += "OK"
            except ValueError:
                logging.info("등록 안 된 임시 장애물 ID %s 이므로 무시", obstacle_id)
                # TODO - 삭제 요청 무시하는 응답 메시지 추가
                response += "ERR 등록 안 된 임시 장애물"
        logging.info("응답 메시지: %s", response)
        self.client_sock.sendall(bytes(response, 'UTF-8'))


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    # install_handler()
    print('\n>>> Press Ctrl-C or Ctrl-Break to QUIT...\n')
    signal.signal(signal.SIGINT, signal_handler)
    rs = RouteServer()
    rs.main_loop()
