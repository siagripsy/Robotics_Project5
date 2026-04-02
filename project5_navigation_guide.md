# Project 5 Navigation Guide for JetAuto

This guide is based on your own workflow and notes. It covers:

- calculating waypoints 2, 3, and 4 from `room_map.pgm` and `room_map.yaml`
- updating `waypoint_navigation.py` with the real waypoints and real ROS topics
- copying the map files and Python script to the robot
- creating a separate `project5` package inside your existing `~/ros_ws`
- building the package
- running navigation step by step
- improving localization reliability

---

## Robot information

- Robot name: `jetauto`
- Robot IP: `192.168.149.1`
- Username: `jetauto`
- Password: `hiwonder`

---

## Overall plan

1. Prepare the map files on your laptop
2. Calculate waypoints 2, 3, and 4 from the map
3. Update `waypoint_navigation.py`
4. Find the real ROS topics and parameters on the robot
5. Copy the maps to the robot
6. Create a separate `project5` package in `~/ros_ws/src`
7. Copy the Python script into that package
8. Build the workspace
9. Run controller, navigation, and RViz
10. Set the initial pose in RViz
11. Run the Python script
12. Improve reliability if localization is lost

---

# Part 1: Calculate waypoints 2, 3, and 4

According to the lab instructions, you must inspect both:

- `room_map.pgm`
- `room_map.yaml`

You need to find the pixel coordinates of waypoints 2, 3, and 4 in the image, then convert them to ROS map coordinates.

---

## Step 1. Open `room_map.yaml`

Open the file and find these values:

```yaml
resolution: 0.05
origin: [-10.0, -10.0, 0.0]
```

You need:

- `resolution`
- `origin_x`
- `origin_y`

---

## Step 2. Open `room_map.pgm`

Open `room_map.pgm` in an image editor such as:

- GIMP
- Paint
- any image viewer that shows pixel coordinates

Find the pixel coordinates of:

- waypoint 2
- waypoint 3
- waypoint 4

Write them down like this:

```text
Waypoint 2: pixel_x = ?, pixel_y = ?
Waypoint 3: pixel_x = ?, pixel_y = ?
Waypoint 4: pixel_x = ?, pixel_y = ?
```

---

## Step 3. Find image height

You also need the image height.

On Linux, you can try:

```bash
file room_map.pgm
```

or:

```bash
identify room_map.pgm
```

If your image editor shows width and height, that is enough.

---

## Step 4. Convert pixel coordinates to ROS map coordinates

Use this formula:

```text
x_map = origin_x + pixel_x * resolution
y_map = origin_y + (image_height - pixel_y) * resolution
```

### Example

If:

```yaml
resolution: 0.05
origin: [-10.0, -10.0, 0.0]
```

and:

```text
image_height = 400
pixel_x = 300
pixel_y = 120
```

then:

```text
x_map = -10.0 + 300 * 0.05 = 5.0
y_map = -10.0 + (400 - 120) * 0.05 = 4.0
```

So the waypoint becomes:

```python
(5.0, 4.0, 0.0)
```

---

## Step 5. Add the new waypoints to the Python script

Your current file has only waypoint 1:

```python
waypoints = [
    (-0.825, 0.2, 0.0),
]
```

After calculating points 2, 3, and 4, update it like this:

```python
waypoints = [
    (-0.825, 0.2, 0.0),   # waypoint 1
    (x2, y2, yaw2),       # waypoint 2
    (x3, y3, yaw3),       # waypoint 3
    (x4, y4, yaw4),       # waypoint 4
]
```

### About `yaw`

For a first test, you can use:

```python
0.0
```

for all of them.

Later, if needed:

- facing right → `0.0`
- facing up → `90.0`
- facing left → `180.0`
- facing down → `-90.0`

---

# Part 2: Find the real ROS topics and parameters on the robot

You must check the real topics on your robot and update the code accordingly.

The script currently uses these defaults:

```python
map_frame = rospy.get_param('~map_frame', 'jetauto_1/map')
move_base_result = rospy.get_param('~move_base_result', '/jetauto_1/move_base/result')

goal_pub = rospy.Publisher('/jetauto_1/move_base_simple/goal', PoseStamped, queue_size=1)
mark_pub = rospy.Publisher('jetauto_1/path_point', MarkerArray, queue_size=100)
```

These may need to be changed.

---

## Step 1. Connect to the robot with SSH

Run this on your laptop:

```bash
ssh jetauto@192.168.149.1
```

Password:

```text
hiwonder
```

---

## Step 2. Source ROS on the robot

Run these commands on the robot:

```bash
source /opt/ros/melodic/setup.bash
source ~/jetauto_ws/devel/setup.bash
```

---

## Step 3. Start the required ROS nodes before checking topics

You need the navigation system running before the topics appear.

### Terminal 1 on the robot

```bash
sudo systemctl stop start_app_node.service
source /opt/ros/melodic/setup.bash
source ~/jetauto_ws/devel/setup.bash
roslaunch jetauto_controller jetauto_controller.launch
```

### Terminal 2 on the robot

```bash
source /opt/ros/melodic/setup.bash
source ~/jetauto_ws/devel/setup.bash
roslaunch jetauto_navigation navigation.launch map:=room_map
```

### Terminal 3 on the robot

```bash
source /opt/ros/melodic/setup.bash
source ~/jetauto_ws/devel/setup.bash
roslaunch jetauto_navigation rviz_navigation.launch
```

---

## Step 4. Find the real topics

Open another terminal on the robot and run:

```bash
source /opt/ros/melodic/setup.bash
source ~/jetauto_ws/devel/setup.bash
rostopic list | grep move_base
```

Then:

```bash
rostopic list | grep goal
```

Then:

```bash
rostopic list | grep path_point
```

Then:

```bash
rostopic list | grep map
```

---

## Step 5. Find the real frame names

Try:

```bash
rosparam list | grep frame
```

and:

```bash
rosparam list | grep map
```

You can also inspect TF:

```bash
rostopic echo /tf -n 5
```

---

## Step 6. Update the Python code with the real topic names

### Example 1: if your topics really use `jetauto_1`

Then keep or update like this:

```python
map_frame = rospy.get_param('~map_frame', 'jetauto_1/map')
move_base_result = rospy.get_param('~move_base_result', '/jetauto_1/move_base/result')

goal_pub = rospy.Publisher('/jetauto_1/move_base_simple/goal', PoseStamped, queue_size=1)
mark_pub = rospy.Publisher('/jetauto_1/path_point', MarkerArray, queue_size=100)
```

### Example 2: if your topics do not use `jetauto_1`

Then update like this:

```python
map_frame = rospy.get_param('~map_frame', 'map')
move_base_result = rospy.get_param('~move_base_result', '/move_base/result')

goal_pub = rospy.Publisher('/move_base_simple/goal', PoseStamped, queue_size=1)
mark_pub = rospy.Publisher('/path_point', MarkerArray, queue_size=100)
```

### Important note

Use a leading `/` for `mark_pub` if the topic is global.

Better:

```python
mark_pub = rospy.Publisher('/jetauto_1/path_point', MarkerArray, queue_size=100)
```

instead of:

```python
mark_pub = rospy.Publisher('jetauto_1/path_point', MarkerArray, queue_size=100)
```

---

# Part 3: Copy the map files to the robot

The map files must go here on the robot:

```bash
~/jetauto_ws/src/jetauto_slam/maps
```

---

## Step 1. Copy the map files from your laptop to the robot home folder

Run these on your laptop:

```bash
scp room_map.pgm jetauto@192.168.149.1:/home/jetauto/
scp room_map.yaml jetauto@192.168.149.1:/home/jetauto/
```

---

## Step 2. Move the map files to the correct folder on the robot

SSH into the robot if needed:

```bash
ssh jetauto@192.168.149.1
```

Then run on the robot:

```bash
mkdir -p ~/jetauto_ws/src/jetauto_slam/maps
mv ~/room_map.pgm ~/jetauto_ws/src/jetauto_slam/maps/
mv ~/room_map.yaml ~/jetauto_ws/src/jetauto_slam/maps/
```

---

## Step 3. Check that the files are in the correct place

Run on the robot:

```bash
ls -l ~/jetauto_ws/src/jetauto_slam/maps
```

---

# Part 4: Create a separate `project5` package inside your existing `~/ros_ws`

You said you already have `~/ros_ws` from previous projects and inside it you created `lab6`.
For this project, you want a separate package called `project5` so it does not get mixed up.

That is a good idea.

---

## Step 1. Go to your workspace source folder

Run on the robot:

```bash
cd ~/ros_ws/src
```

---

## Step 2. Create the new package

Run on the robot:

```bash
catkin_create_pkg project5 rospy std_msgs geometry_msgs move_base_msgs visualization_msgs
```

---

## Step 3. Create the `scripts` folder

Run on the robot:

```bash
mkdir -p ~/ros_ws/src/project5/scripts
```

---

## Step 4. Check that the package exists

Run on the robot:

```bash
ls -l ~/ros_ws/src/project5
```

You should see the package folder.

---

# Part 5: Copy the Python script into the `project5` package

You will first update `waypoint_navigation.py` on your laptop, then copy it to the robot.

---

## Step 1. Copy the Python file from your laptop to the robot home folder

Run on your laptop:

```bash
scp waypoint_navigation.py jetauto@192.168.149.1:/home/jetauto/
```

---

## Step 2. Move the script into the `project5/scripts` folder

Run on the robot:

```bash
mv ~/waypoint_navigation.py ~/ros_ws/src/project5/scripts/
```

---

## Step 3. Make the script executable

Run on the robot:

```bash
chmod +x ~/ros_ws/src/project5/scripts/waypoint_navigation.py
```

---

## Step 4. Check the file is in the right place

Run on the robot:

```bash
ls -l ~/ros_ws/src/project5/scripts
```

---

# Part 6: Build the `~/ros_ws` workspace

Since `project5` is inside `~/ros_ws/src`, you must build `~/ros_ws`.

Run on the robot:

```bash
cd ~/ros_ws
source /opt/ros/melodic/setup.bash
catkin_make
```

If the build succeeds, source the workspace:

```bash
source ~/ros_ws/devel/setup.bash
```

### Good practice

Add both sources before running ROS commands related to this package:

```bash
source /opt/ros/melodic/setup.bash
source ~/ros_ws/devel/setup.bash
```

---

# Part 7: Full run sequence for Project 5

You said that for this project:

- you will execute steps 3, 4, 5, and 6 normally
- instead of manually setting points in steps 7, 8, and 9, you will use the Python script

That is fine.

But you still need to set the **initial pose** in RViz using **2D Pose Estimate** before running the script.

The script sends goals.
It does **not** replace initial localization.

---

## Terminal 1 on the robot: stop service and start controller

```bash
sudo systemctl stop start_app_node.service
source /opt/ros/melodic/setup.bash
source ~/jetauto_ws/devel/setup.bash
roslaunch jetauto_controller jetauto_controller.launch
```

---

## Terminal 2 on the robot: start navigation stack

```bash
source /opt/ros/melodic/setup.bash
source ~/jetauto_ws/devel/setup.bash
roslaunch jetauto_navigation navigation.launch map:=room_map
```

---

## Terminal 3 on the robot: start RViz

```bash
source /opt/ros/melodic/setup.bash
source ~/jetauto_ws/devel/setup.bash
roslaunch jetauto_navigation rviz_navigation.launch
```

---

## In RViz: set the initial pose

In RViz:

1. click **2D Pose Estimate**
2. click and drag on the map where the robot really is
3. make sure the direction arrow matches the real robot direction

This step is required.

---

## Terminal 4 on the robot: source `~/ros_ws` and run the script

Run on the robot:

```bash
source /opt/ros/melodic/setup.bash
source ~/ros_ws/devel/setup.bash
rosrun project5 waypoint_navigation.py
```

When the script asks you to press Enter, press Enter in that terminal.

---

# Part 8: Recommended order for opening terminals

## Terminal 1

```bash
sudo systemctl stop start_app_node.service
source /opt/ros/melodic/setup.bash
source ~/jetauto_ws/devel/setup.bash
roslaunch jetauto_controller jetauto_controller.launch
```

## Terminal 2

```bash
source /opt/ros/melodic/setup.bash
source ~/jetauto_ws/devel/setup.bash
roslaunch jetauto_navigation navigation.launch map:=room_map
```

## Terminal 3

```bash
source /opt/ros/melodic/setup.bash
source ~/jetauto_ws/devel/setup.bash
roslaunch jetauto_navigation rviz_navigation.launch
```

## Terminal 4

```bash
source /opt/ros/melodic/setup.bash
source ~/ros_ws/devel/setup.bash
rosrun project5 waypoint_navigation.py
```

---

# Part 9: Recommended code sections to edit in `waypoint_navigation.py`

Below are the main parts you will edit.

---

## 1. The waypoint list

Replace:

```python
waypoints = [
    (-0.825, 0.2, 0.0),
]
```

with something like:

```python
waypoints = [
    (-0.825, 0.2, 0.0),   # waypoint 1
    (x2, y2, 0.0),        # waypoint 2
    (x3, y3, 0.0),        # waypoint 3
    (x4, y4, 0.0),        # waypoint 4
]
```

---

## 2. The map frame and result topic

Replace these defaults with the real values found on your robot:

```python
map_frame = rospy.get_param('~map_frame', 'jetauto_1/map')
move_base_result = rospy.get_param('~move_base_result', '/jetauto_1/move_base/result')
```

---

## 3. The goal publisher and marker publisher

Replace these with the real values found on your robot:

```python
goal_pub = rospy.Publisher('/jetauto_1/move_base_simple/goal', PoseStamped, queue_size=1)
mark_pub = rospy.Publisher('/jetauto_1/path_point', MarkerArray, queue_size=100)
```

---

# Part 10: How to improve localization reliability and navigation reliability

The challenge says there is a high chance the robot will lose localization, and you should improve reliability without installing any new package.

These are the best practical things to do.

---

## 1. Set the initial pose very carefully

This is the most important thing.

In RViz:

- place the robot at the correct location
- match the arrow direction carefully
- test with a short goal first

If the initial pose is wrong, the robot may quickly drift or fail.

---

## 2. Put waypoints in open areas

Avoid putting waypoints:

- too close to walls
- too close to corners
- in narrow spaces
- very close to obstacles

Better waypoints are:

- near the middle of open free space
- with enough clearance around them

---

## 3. Use smooth yaw values

Avoid making the robot rotate sharply at each point.

For the first run, use simple yaw values such as:

```python
0.0
```

for all points if possible.

---

## 4. Keep the delay between waypoints

Your current script already waits 2 seconds between waypoints.
That is useful.

If needed, increase this:

```python
rospy.sleep(3.0)
```

This gives the robot time to stabilize before the next move.

---

## 5. Add retry logic for failed goals

Right now your script stops on failure states such as:

- status 4
- status 5
- status 9

A better idea is:

- retry the same waypoint once or twice if the goal is aborted or rejected
- stop only after repeated failure

### Good practical rule

- status 3 → success, move to next waypoint
- status 4 → retry same waypoint
- status 5 → retry same waypoint
- status 9 → likely localization problem, stop and reinitialize

---

## 6. Use shorter segments if needed

If one waypoint is too far away, add an extra intermediate waypoint.

This often improves reliability because the robot does not have to travel a long distance in one command.

---

## 7. Test with one short manual goal before running the script

Before running the script, use RViz once:

- set the initial pose
- send one short nearby goal

If that works well, then run the script.

---

## 8. If available, reduce navigation speed

If your planner parameters allow it, lower speed values can help:

- lower max linear speed
- lower max angular speed

This can make localization and navigation more stable.

---

# Part 11: Suggested execution workflow each time

Use this checklist every time you test.

---

## Before running

- map files copied to `~/jetauto_ws/src/jetauto_slam/maps`
- script copied to `~/ros_ws/src/project5/scripts`
- script made executable
- `~/ros_ws` built successfully
- correct ROS topic names inserted into the Python file
- correct waypoint coordinates inserted into the Python file

---

## Running

1. start controller
2. start navigation stack
3. start RViz
4. set initial pose with 2D Pose Estimate
5. optionally test one short 2D Nav Goal
6. source `~/ros_ws`
7. run the script

---

# Part 12: Quick command summary

## SSH to robot

```bash
ssh jetauto@192.168.149.1
```

## Copy map files from laptop to robot

```bash
scp room_map.pgm jetauto@192.168.149.1:/home/jetauto/
scp room_map.yaml jetauto@192.168.149.1:/home/jetauto/
```

## Copy Python script from laptop to robot

```bash
scp waypoint_navigation.py jetauto@192.168.149.1:/home/jetauto/
```

## Move map files on robot

```bash
mkdir -p ~/jetauto_ws/src/jetauto_slam/maps
mv ~/room_map.pgm ~/jetauto_ws/src/jetauto_slam/maps/
mv ~/room_map.yaml ~/jetauto_ws/src/jetauto_slam/maps/
```

## Create `project5` package

```bash
cd ~/ros_ws/src
catkin_create_pkg project5 rospy std_msgs geometry_msgs move_base_msgs visualization_msgs
mkdir -p ~/ros_ws/src/project5/scripts
```

## Move script into package

```bash
mv ~/waypoint_navigation.py ~/ros_ws/src/project5/scripts/
chmod +x ~/ros_ws/src/project5/scripts/waypoint_navigation.py
```

## Build workspace

```bash
cd ~/ros_ws
source /opt/ros/melodic/setup.bash
catkin_make
source ~/ros_ws/devel/setup.bash
```

## Run controller

```bash
sudo systemctl stop start_app_node.service
source /opt/ros/melodic/setup.bash
source ~/jetauto_ws/devel/setup.bash
roslaunch jetauto_controller jetauto_controller.launch
```

## Run navigation

```bash
source /opt/ros/melodic/setup.bash
source ~/jetauto_ws/devel/setup.bash
roslaunch jetauto_navigation navigation.launch map:=room_map
```

## Run RViz

```bash
source /opt/ros/melodic/setup.bash
source ~/jetauto_ws/devel/setup.bash
roslaunch jetauto_navigation rviz_navigation.launch
```

## Run the Python script

```bash
source /opt/ros/melodic/setup.bash
source ~/ros_ws/devel/setup.bash
rosrun project5 waypoint_navigation.py
```

---

# Final note

The one manual step you still need in RViz is:

- **2D Pose Estimate**

Even if you use the Python script for all waypoints, you still need to initialize localization first.
