#!/usr/bin/env python3
import sys
import select
import termios
import tty

import rospy
from geometry_msgs.msg import Twist

VALID_TOPICS = (
    '/jetauto_controller/cmd_vel',
    '/cmd_vel',
    '/jetauto_1/cmd_vel',
    '/jetauto_1/jetauto_controller/cmd_vel',
)

msg = """
========================================
JetAuto Keyboard Controller
========================================
Up Arrow    : move forward
Down Arrow  : move backward
Left Arrow  : move sideways toward left
Right Arrow : move sideways toward right
Space       : stop
q           : quit
z           : turn counter clockwise
x           : turn clockwise
1           : increase linear speed
2           : decrease linear speed
3           : increase angular speed
4           : decrease angular speed
========================================
"""


def get_key():
    tty.setraw(sys.stdin.fileno())
    rlist, _, _ = select.select([sys.stdin], [], [], 0.1)

    if rlist:
        key = sys.stdin.read(1)
        if key == '\x1b':
            key2 = sys.stdin.read(1)
            key3 = sys.stdin.read(1)
            key = key + key2 + key3
    else:
        key = ''

    termios.tcsetattr(sys.stdin, termios.TCSADRAIN, settings)
    return key


def prompt_topic():
    print('Select cmd_vel publisher topic:')
    for topic in VALID_TOPICS:
        print('  {}'.format(topic))

    while True:
        selected_topic = input('Enter publisher topic: ').strip()
        if selected_topic in VALID_TOPICS:
            return selected_topic
        print('Invalid topic. Please choose one of the listed topics.')


def print_speed_change(label, speed):
    print('{}: {:.2f}'.format(label, speed))


def main():
    publisher_topic = prompt_topic()

    rospy.init_node('jetauto_keyboard_controller')
    pub = rospy.Publisher(publisher_topic, Twist, queue_size=10)

    linear_speed = 0.05
    angular_speed = 0.05

    linear_step = 0.01
    angular_step = 0.01

    min_linear_speed = 0.02
    max_linear_speed = 0.50

    min_angular_speed = 0.02
    max_angular_speed = 1.00

    current_twist = Twist()
    rate = rospy.Rate(10)

    print(msg)
    print('Publisher topic: {}'.format(publisher_topic))

    while not rospy.is_shutdown():
        key = get_key()

        if key == '\x1b[A':      # Up arrow
            current_twist = Twist()
            current_twist.linear.x = linear_speed

        elif key == '\x1b[B':    # Down arrow
            current_twist = Twist()
            current_twist.linear.x = -linear_speed

        elif key == '\x1b[D':    # Left arrow
            current_twist = Twist()
            current_twist.linear.y = linear_speed

        elif key == '\x1b[C':    # Right arrow
            current_twist = Twist()
            current_twist.linear.y = -linear_speed

        elif key == 'z':
            current_twist = Twist()
            current_twist.angular.z = angular_speed

        elif key == 'x':
            current_twist = Twist()
            current_twist.angular.z = -angular_speed

        elif key == ' ':
            current_twist = Twist()

        elif key == '1':
            linear_speed = min(linear_speed + linear_step, max_linear_speed)
            print_speed_change('Linear speed increased', linear_speed)

        elif key == '2':
            linear_speed = max(linear_speed - linear_step, min_linear_speed)
            print_speed_change('Linear speed decreased', linear_speed)

        elif key == '3':
            angular_speed = min(angular_speed + angular_step, max_angular_speed)
            print_speed_change('Angular speed increased', angular_speed)

        elif key == '4':
            angular_speed = max(angular_speed - angular_step, min_angular_speed)
            print_speed_change('Angular speed decreased', angular_speed)

        elif key == 'q':
            current_twist = Twist()
            pub.publish(current_twist)
            break

        pub.publish(current_twist)
        rate.sleep()


if __name__ == '__main__':
    settings = termios.tcgetattr(sys.stdin)
    try:
        main()
    except rospy.ROSInterruptException:
        pass
