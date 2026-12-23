// Texts for the names that the library dreame_client uses.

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
    // charging and station, as far as not above
    case "not_charging": return qsTr("Not charging")
    case "return_to_charge": return qsTr("Returning to charge")
    case "returning_for_dry_mop": return qsTr("Returning to dry the mops")
    // suction
    case "quiet": return qsTr("Quiet")
    case "standard": return qsTr("Standard")
    case "strong": return qsTr("Strong")
    case "turbo": return qsTr("Turbo")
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
 * Make any name readable. Rare ones have no translation and stay English.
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
