from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from prog import LineFollowerRobot, VARIANT_TITLE, measurements_normal

@dataclass
class RobotStatus:
    name: str
    sensors: dict[str, Any]
    actuators: dict[str, Any]
    mode: str | None = None
    last_error: str | None = None

class RobotService:
    """Адаптер над вашей моделью робота из ЛР1."""

    def __init__(self) -> None:
        self.robot = LineFollowerRobot()
        self._current_scenario: str | None = None

    def get_status(self) -> RobotStatus:
        sensors = {f"ИК датчик {i+1}": round(self.robot.last_norm[i], 2) for i in range(5)}
        actuators = {"Левое колесо": round(self.robot.motors.left, 2), "Правое колесо": round(self.robot.motors.right, 2)}
        mode = self._current_scenario
        last_error = f"Последняя ошибка позиции: {round(self.robot.last_error, 2)}" if self.robot.last_error != 0 else None
        return RobotStatus(name=VARIANT_TITLE, sensors=sensors, actuators=actuators, mode=mode, last_error=last_error)

    def stop(self) -> None:
        self._current_scenario = None
        self.robot.motors.drive(0, 0)

    def run_scenario_a(self) -> str:
        self._current_scenario = "A"
        result = self.robot.calibrate()
        return result

    def run_scenario_b(self) -> str:
        self._current_scenario = "B"
        result = self.robot.follow_line(measurements_normal, "Робот идёт по линии")
        return result

    def set_param(self, param: str, value: str) -> str:
        try:
            val = float(value)
        except ValueError:
            raise ValueError(f"Значение должно быть числом: {value}")
        if param == "kp":
            self.robot.pid.kp = val
        elif param == "ki":
            self.robot.pid.ki = val
        elif param == "kd":
            self.robot.pid.kd = val
        elif param == "base_speed":
            self.robot.base_speed = val
        else:
            raise ValueError(f"Неизвестный параметр: {param}. Доступны: kp, ki, kd, base_speed")
        return f"Параметр {param} установлен в {val}"

    def get_param(self, param: str) -> str:
        if param == "kp":
            return f"kp = {self.robot.pid.kp}"
        elif param == "ki":
            return f"ki = {self.robot.pid.ki}"
        elif param == "kd":
            return f"kd = {self.robot.pid.kd}"
        elif param == "base_speed":
            return f"base_speed = {self.robot.base_speed}"
        else:
            raise ValueError(f"Неизвестный параметр: {param}. Доступны: kp, ki, kd, base_speed")