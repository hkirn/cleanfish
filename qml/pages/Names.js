// Texts for the names that the library dreame_client uses.

/**
 * Name a room of the map.
 * @param {Object} room  see core.models.RobotMap
 * @returns {string} name given by the user, otherwise its type, both with a number if necessary
 */
function room(room) {
    if (room.name) return room.name
    var text = roomKind(room.kind)
    if (text === "") return qsTr("Room %1").arg(room.number)
    return room.number > 1 ? text + " " + room.number : text
}

/**
 * Translate the type of a room.
 * @param {string} kind  name used by the library
 * @returns {string} translated text, "" if it says nothing
 */
function roomKind(kind) {
    switch (kind) {
    case "living_room": return qsTr("Living room")
    case "primary_bedroom": return qsTr("Bedroom")
    case "study": return qsTr("Study")
    case "kitchen": return qsTr("Kitchen")
    case "dining_hall": return qsTr("Dining room")
    case "bathroom": return qsTr("Bathroom")
    case "balcony": return qsTr("Balcony")
    case "corridor": return qsTr("Hall")
    case "utility_room": return qsTr("Utility room")
    case "closet": return qsTr("Closet")
    case "meeting_room": return qsTr("Meeting room")
    case "office": return qsTr("Office")
    case "fitness_area": return qsTr("Fitness room")
    case "recreation_area": return qsTr("Recreation room")
    case "secondary_bedroom": return qsTr("Second bedroom")
    case "room":
    default: return ""
    }
}

/**
 * Translate a state, warning, suction level or wearing part.
 * @param {string} name  name used by the library
 * @returns {string} translated text, "" if there is none
 */
function translated(name) {
    switch (name) {
    // states
    case "sweeping": return qsTr("Sweeping")
    case "mopping": return qsTr("Mopping")
    case "sweeping_and_mopping": return qsTr("Sweeping and mopping")
    case "idle": return qsTr("Idle")
    case "paused": return qsTr("Paused")
    case "error": return qsTr("Error")
    case "returning": return qsTr("Returning to the station")
    case "charging": return qsTr("Charging")
    case "drying": return qsTr("Drying the mops")
    case "washing": return qsTr("Washing the mops")
    case "washing_paused": return qsTr("Washing paused")
    case "returning_to_wash": return qsTr("Returning to wash the mops")
    case "building": return qsTr("Mapping")
    case "charging_completed": return qsTr("Fully charged")
    case "upgrading": return qsTr("Updating the firmware")
    case "returning_install_mop": return qsTr("Returning to attach the mops")
    case "returning_remove_mop": return qsTr("Returning to remove the mops")
    case "water_check": return qsTr("Checking the water")
    case "clean_add_water": return qsTr("Filling up water")
    case "auto_emptying": return qsTr("Emptying the dust box")
    case "returning_auto_empty": return qsTr("Returning to empty the dust box")
    case "remote_control": return qsTr("Remote control")
    case "smart_charging": return qsTr("Smart charging")
    case "second_cleaning": return qsTr("Second cleaning")
    case "spot_cleaning": return qsTr("Spot cleaning")
    case "waiting_for_task": return qsTr("Waiting for a task")
    case "station_cleaning": return qsTr("Cleaning the station")
    case "returning_to_drain": return qsTr("Returning to drain")
    case "draining": return qsTr("Draining")
    case "auto_water_draining": return qsTr("Draining water")
    case "emptying": return qsTr("Emptying")
    case "dust_bag_drying": return qsTr("Drying the dust bag")
    case "dust_bag_drying_paused": return qsTr("Drying the dust bag paused")
    case "shortcut": return qsTr("Running a shortcut")
    case "changing_mop": return qsTr("Changing the mops")
    case "installing_mop": return qsTr("Attaching the mops")
    case "uninstalling_mop": return qsTr("Removing the mops")
    case "entering_dock": return qsTr("Entering the station")
    case "leaving_dock": return qsTr("Leaving the station")
    case "clean_summon": return qsTr("Called for cleaning")
    case "station_reset": return qsTr("Resetting the station")
    case "human_following": return qsTr("Following a person")
    case "heading_to_extra_cleaning": return qsTr("On the way to the extra cleaning")
    case "extra_cleaning": return qsTr("Extra cleaning")
    case "finding_pet": return qsTr("Looking for the pet")
    case "finding_pet_paused": return qsTr("Looking for the pet paused")
    case "monitoring": return qsTr("Monitoring")
    case "monitoring_paused": return qsTr("Monitoring paused")
    case "initial_deep_cleaning": return qsTr("First deep cleaning")
    case "initial_deep_cleaning_paused": return qsTr("First deep cleaning paused")
    case "sanitizing": return qsTr("Sanitizing")
    case "sanitizing_with_dry": return qsTr("Sanitizing and drying")
    case "changing_mop_paused": return qsTr("Changing the mops paused")
    case "floor_maintaining": return qsTr("Floor care")
    case "floor_maintaining_paused": return qsTr("Floor care paused")
    case "remote_pickup": return qsTr("Remote pickup")
    case "arranging_items": return qsTr("Tidying up")
    case "pet_guarding": return qsTr("Watching the pet")
    case "pet_guarding_paused": return qsTr("Watching the pet paused")
    case "intelligent_recharging": return qsTr("Smart recharging")
    case "assisted_cleaning": return qsTr("Assisted cleaning")
    case "navigating_to_climber": return qsTr("On the way to the stair climber")
    case "docking_to_climber": return qsTr("Docking to the stair climber")
    case "climber_docked": return qsTr("Docked to the stair climber")
    case "climber_navigating": return qsTr("Stair climber is driving")
    case "climbing_stairs": return qsTr("Climbing stairs")
    case "climbing_stairs_completed": return qsTr("Stairs climbed")
    case "climber_at_dock": return qsTr("Stair climber is at the station")
    case "climber_leaving_dock": return qsTr("Stair climber is leaving the station")
    // charging and station, as far as not above
    case "not_charging": return qsTr("Not charging")
    case "return_to_charge": return qsTr("Returning to charge")
    case "returning_for_dry_mop": return qsTr("Returning to dry the mops")
    // suction
    case "quiet": return qsTr("Quiet")
    case "standard": return qsTr("Standard")
    case "strong": return qsTr("Strong")
    case "turbo": return qsTr("Turbo")
    case "maximum": return qsTr("Maximum")
    // mop humidity
    case "slightly_dry": return qsTr("Slightly damp")
    case "moist": return qsTr("Damp")
    case "wet": return qsTr("Wet")
    // consumables
    case "main_brush": return qsTr("Main brush")
    case "side_brush": return qsTr("Side brush")
    case "filter": return qsTr("Filter")
    case "sensors": return qsTr("Sensors")
    case "mop_pad": return qsTr("Mop pads")
    // errors and warnings
    case "drop": return qsTr("Wheels are in the air")
    case "drop_repeat": return qsTr("Wheels are in the air")
    case "cliff": return qsTr("Check the cliff sensors")
    case "bumper": return qsTr("Bumper is stuck")
    case "bumper_repeat": return qsTr("Bumper is stuck")
    case "gesture": return qsTr("Robot is tilted")
    case "box": return qsTr("Dust box is missing")
    case "waterbox_empty": return qsTr("Water tank is empty")
    case "box_full": return qsTr("Dust box is full")
    case "brush": return qsTr("Main brush is blocked")
    case "left_wheel_motor": return qsTr("Left wheel is blocked")
    case "right_wheel_motor": return qsTr("Right wheel is blocked")
    case "charger_get": return qsTr("Station not found")
    case "battery_low": return qsTr("Battery is low")
    case "low_battery_turn_off": return qsTr("Battery is low, switching off")
    case "charge_fault": return qsTr("Charging error")
    case "battery_fault": return qsTr("Battery error")
    case "blocked": return qsTr("Path is blocked")
    case "blocked_by_obstacle": return qsTr("Blocked by an obstacle")
    case "filter_blocked": return qsTr("Filter is blocked or wet")
    case "laser": return qsTr("Laser sensor error")
    case "lds_error": return qsTr("Laser sensor error")
    case "lds_bumper": return qsTr("Laser sensor is blocked")
    case "no_go_zone": return qsTr("Robot is in a no-go zone")
    case "restricted": return qsTr("Robot is in a no-go zone")
    case "route": return qsTr("Target cannot be reached")
    case "remove_mop": return qsTr("Remove the mops")
    case "mop_removed": return qsTr("A mop has come off")
    case "mop_pad_stop_rotate": return qsTr("A mop does not turn")
    case "mop_install_failed": return qsTr("Mops could not be attached")
    case "check_mop_install": return qsTr("Check the mops")
    case "mop_not_installed": return qsTr("Mops are missing")
    case "mop_not_detected": return qsTr("Mops not detected")
    case "dirty_tank_not_installed": return qsTr("Dirty water tank is missing")
    case "dirty_water_tank_full": return qsTr("Dirty water tank is full")
    case "dirty_water_tank": return qsTr("Check the dirty water tank")
    case "dirty_water_tank_blocked": return qsTr("Dirty water tank is blocked")
    case "dirty_water_tank_pump": return qsTr("Dirty water pump error")
    case "water_tank": return qsTr("Check the clean water tank")
    case "water_tank_dry": return qsTr("Clean water tank is empty")
    case "bin_full": return qsTr("Dust bag is full or the duct is blocked")
    case "bin_open": return qsTr("Lid of the station is open or the dust bag is missing")
    case "dust_bag_full": return qsTr("Dust bag is full")
    case "clean_mop_pad": return qsTr("Clean the washboard")
    case "clean_tank_level": return qsTr("Fill up the clean water tank")
    case "dirty_tank_level": return qsTr("Water level in the station is too high")
    case "washboard_level": return qsTr("Water level in the washboard is too high")
    case "washboard_not_working": return qsTr("Washboard does not work")
    case "drainage_failed": return qsTr("Draining failed")
    case "wash_failed": return qsTr("Washing the mops failed")
    case "no_mop_in_station": return qsTr("No mops in the station")
    case "station_disconnected": return qsTr("Station has no power")
    case "dock_error": return qsTr("Station error")
    case "return_to_charge_failed": return qsTr("Could not return to the station")
    case "robot_stuck": return qsTr("Robot is stuck")
    case "robot_stuck_repeat": return qsTr("Robot is stuck")
    case "robot_stuck_on_tables": return qsTr("Stuck under furniture")
    case "robot_stuck_on_passage": return qsTr("Stuck in a narrow passage")
    case "robot_stuck_on_threshold": return qsTr("Stuck on a threshold")
    case "robot_stuck_on_low_lying_area": return qsTr("Stuck in a low area")
    case "robot_stuck_on_ramp": return qsTr("Stuck on a ramp")
    case "robot_stuck_on_obstacle": return qsTr("Stuck at an obstacle")
    case "robot_stuck_on_slippery_surface": return qsTr("Stuck on a slippery surface")
    case "robot_stuck_on_carpet": return qsTr("Stuck on a carpet")
    case "robot_stuck_on_curtain": return qsTr("Stuck in a curtain")
    case "slippery_floor": return qsTr("Floor is slippery")
    case "internal_error": return qsTr("Internal error of the robot")
    case "no_error": return qsTr("No error")
    case "optical_flow": return qsTr("Optical flow sensor error")
    case "tankbox": return qsTr("Check the water tank")
    case "fan": return qsTr("Filter is blocked or wet")
    case "turn_suffocate": return qsTr("Robot is stuck and cannot turn")
    case "forward_suffocate": return qsTr("Robot is stuck and cannot move forward")
    case "battery_percentage": return qsTr("Battery level error")
    case "heart": return qsTr("Internal error of the robot")
    case "camera_occlusion": return qsTr("Clean the camera")
    case "move": return qsTr("Motion sensor error")
    case "flow_shielding": return qsTr("Clean the optical sensor")
    case "infrared_shielding": return qsTr("Infrared sensor is blocked")
    case "charge_no_electric": return qsTr("Station has no power")
    case "fan_speed_error": return qsTr("Fan speed error")
    case "leftwhell_speed": return qsTr("Left wheel speed error")
    case "rightwhell_speed": return qsTr("Right wheel speed error")
    case "bmi055_acce": return qsTr("Acceleration sensor error")
    case "bmi055_gyro": return qsTr("Gyroscope error")
    case "xv7001": return qsTr("Gyroscope error")
    case "left_magnet": return qsTr("Left magnetic sensor error")
    case "right_magnet": return qsTr("Right magnetic sensor error")
    case "flow_error": return qsTr("Flow sensor error")
    case "infrared_fault": return qsTr("Infrared sensor error")
    case "camera_fault": return qsTr("Camera error")
    case "strong_magnet": return qsTr("Strong magnetic field")
    case "water_pump": return qsTr("Water pump error")
    case "rtc": return qsTr("Clock error")
    case "auto_key_trig": return qsTr("Internal error of the robot")
    case "p3v3": return qsTr("Internal error of the robot")
    case "camera_idle": return qsTr("Internal error of the robot")
    case "edge": return qsTr("Edge sensor error")
    case "carpet": return qsTr("Start the robot away from the carpet")
    case "ultrasonic": return qsTr("Ultrasonic sensor error")
    case "robot_in_hidden_room": return qsTr("Robot is in a hidden area of the map")
    case "lds_failed_to_lift": return qsTr("Laser sensor cannot be raised")
    case "retractable_leg_stuck": return qsTr("Retractable legs are stuck")
    case "robot_stuck_on_pet": return qsTr("People or pets are in the way")
    case "wet_mop_pad": return qsTr("Clean the washboard")
    case "self_test_failed": return qsTr("Self-test of the water supply failed")
    case "mop_holder_error": return qsTr("Check the mop holders in the station")
    case "edge_mop_stop_rotate": return qsTr("Edge mop does not turn")
    case "edge_mop_detached": return qsTr("Edge mop has come off")
    case "chassis_lift_malfunction": return qsTr("Chassis lift error")
    case "mop_cover_error": return qsTr("Check the mop roller and its cover")
    case "roller_mop_error": return qsTr("Check the mop roller and its cover")
    case "robotic_arm_stopped": return qsTr("Robotic arm has stopped")
    case "onboard_water_tank_empty": return qsTr("Water tank of the robot is almost empty")
    case "onboard_dirty_water_tank_full": return qsTr("Dirty water tank of the robot is full")
    case "fluffing_roller_error": return qsTr("Fluffing roller error")
    case "drainage_outlet_filter": return qsTr("Drain filter is blocked")
    case "main_wheels_error": return qsTr("Main wheels error")
    case "unknown_error": return qsTr("Unknown error")
    case "unknown_warning": return qsTr("Unknown warning")
    }
    return ""
}

/**
 * Translate a cleaning mode.
 * @param {string} name  name used by the library
 * @returns {string} translated text, "" if there is none
 */
function mode(name) {
    switch (name) {
    case "sweeping": return qsTr("Sweep")
    case "mopping": return qsTr("Mop")
    case "sweeping_and_mopping": return qsTr("Sweep and mop")
    case "mopping_after_sweeping": return qsTr("Mop after sweeping")
    }
    return ""
}

/**
 * Describe how often the mops are washed during a cleaning.
 * @param {string} value  see core.models.RobotStatus.washing, may be missing
 * @returns {string} translated text, "–" without a value
 */
function washing(value) {
    var parts = String(value || "").split(":")
    if (parts[0] === "area" && parts[1]) return qsTr("Every %1 m²").arg(parts[1])
    if (parts[0] === "time" && parts[1]) return qsTr("Every %1 minutes").arg(parts[1])
    if (parts[0] === "room") return qsTr("After every room")
    if (parts[0] === "intelligent") return qsTr("Automatically")
    return text(parts[0])
}

/**
 * Tell what was cleaned.
 * @param {string} name  see core.models.Cleaning.kind, may be missing
 * @returns {string} translated text
 */
function cleaningKind(name) {
    switch (name) {
    case "cleaning": return qsTr("Complete cleaning")
    case "segment_cleaning": return qsTr("Room cleaning")
    case "zone_cleaning": return qsTr("Zone cleaning")
    case "spot_cleaning": return qsTr("Spot cleaning")
    case "partial_cleaning": return qsTr("Partial cleaning")
    case "shortcut": return qsTr("Shortcut")
    case "summon_clean": return qsTr("Called for cleaning")
    }
    return name ? text(name) : qsTr("Cleaning")
}

/**
 * Tell how a cleaning ended.
 * @param {string} name  see core.models.Cleaning.result, may be missing
 * @returns {string} translated text, "–" without a name
 */
function cleaningResult(name) {
    switch (name) {
    case "completed": return qsTr("Completed")
    case "interrupted": return qsTr("Interrupted")
    case "manually_ended": return qsTr("Ended by hand")
    case "failed": return qsTr("Failed")
    }
    return text(name)
}

/**
 * Tell why a cleaning was interrupted.
 * @param {string} name  see core.models.Cleaning.reason
 * @returns {string} translated text
 */
function interruptReason(name) {
    switch (name) {
    case "task_completed": return qsTr("Task completed")
    case "robot_lifted": return qsTr("Robot was lifted")
    case "robot_fallen": return qsTr("Robot has fallen")
    case "cliff_sensor_error": return qsTr("Check the cliff sensors")
    case "mop_pad_removed": return qsTr("A mop was removed")
    case "mop_pad_fallen_off":
    case "mop_pad_fallen_off_by_table":
    case "mop_pad_fallen_off_by_obstacle":
    case "mop_pad_fallen_off_crossing_obstacle":
    case "mop_pad_abnormally_removed": return qsTr("A mop has come off")
    case "mop_pad_stuck": return qsTr("A mop does not turn")
    case "brush_entangled_by_obstacle":
    case "brush_entangled_by_carpet":
    case "brush_entangled_by_object": return qsTr("Main brush is blocked")
    case "laser_distance_sensor_error": return qsTr("Laser sensor error")
    case "robot_is_stuck_on_step": return qsTr("Stuck on a threshold")
    case "robot_is_stuck_on_obstacle": return qsTr("Stuck at an obstacle")
    case "base_station_powered_off": return qsTr("Station has no power")
    case "abnormal_docking": return qsTr("Could not return to the station")
    case "cannot_find_base_station": return qsTr("Station not found")
    }
    return text(name)
}

/**
 * Tell which rooms the robot did not reach.
 * @param {Array} missed  see core.models.Cleaning.missed
 * @param {Array} rooms  rooms of the map, may be missing
 * @returns {string} names with reasons, only the number if a name is not known, "" without rooms
 */
function missedRooms(missed, rooms) {
    if (!missed || !missed.length) return ""
    var texts = []
    missed.forEach(function(entry) {
        (rooms || []).forEach(function(other) {
            if (other.id === entry.room) texts.push(room(other) + " (" + missReason(entry.reason) + ")")
        })
    })
    if (texts.length === missed.length) return qsTr("Not reached: %1").arg(texts.join(", "))
    return missed.length === 1 ? qsTr("1 room not reached")
                               : qsTr("%1 rooms not reached").arg(missed.length)
}

/**
 * Tell why a room was not reached.
 * @param {string} name  name used by the library
 * @returns {string} translated text
 */
function missReason(name) {
    switch (name) {
    case "blocked_by_virtual_wall": return qsTr("virtual wall")
    case "blocked_by_door": return qsTr("door closed")
    case "blocked_by_threshold":
    case "failed_to_cross_threshold": return qsTr("threshold")
    case "blocked_by_obstacle":
    case "blocked_by_hidden_obstacle":
    case "blocked_by_dynamic_obstacle": return qsTr("obstacle")
    case "blocked_by_carpet":
    case "blocked_by_detected_carpet": return qsTr("carpet")
    case "passage_too_low":
    case "step_too_low": return qsTr("passage too low")
    }
    return text(name)
}

/**
 * Format the start of a cleaning.
 * @param {number} seconds  Unix time in s
 * @returns {string} weekday, date and time in the language of the phone
 */
function startTime(seconds) {
    //: Format of date and time, see the Qt documentation of QDateTime::toString
    return new Date(seconds * 1000).toLocaleString(Qt.locale(), qsTr("ddd, MMM d, hh:mm"))
}

/**
 * Make any name readable. Names that are new in the library stay English.
 * @param {string} name  e.g. "blocked_3", may be missing
 * @returns {string} text, "–" without a name
 */
function text(name) {
    if (!name) return "–"
    // a number at the end only tells variants of the same error apart
    var known = translated(name) || translated(String(name).replace(/_[0-9]+$/, ""))
    if (known) return known
    var words = String(name).replace(/_/g, " ")
    return words.charAt(0).toUpperCase() + words.slice(1)
}
