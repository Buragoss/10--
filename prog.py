import random

VARIANT_ID: int = 1
VARIANT_TITLE: str = "Линейный мобильный робот"
VARIANT_CONTEXT: str = (
"Кратко опишите контекст: среда, целевая функциональность, ключевые ограничения." \
"Белая белая комната с черной направленной линией. Робот двигаеться вдоль направленной линиии при умеренных помехах ИК- датчиков" \
"Роботу нельзя сходить с линии"
    )
SCENARIO_A_ID: str = "SCN-A"
SCENARIO_A_GOAL: str = "Калибровка ИК датчиков на основе обработанных данных"
SCENARIO_B_ID: str = "SCN-B"
SCENARIO_B_GOAL: str = "На основе показаний с ИК-датчиков происходит управление колесами робота"

class PIDController:
    def __init__(self, kp, ki, kd):
        self.kp = kp
        self.ki = ki
        self.kd = kd
        self.prev_error = 0
        self.integral = 0

    def update(self, error, dt=0.1):
        self.integral += error * dt
        derivative = (error - self.prev_error) / dt
        output = self.kp * error + self.ki * self.integral + self.kd * derivative
        self.prev_error = error
        return max(-1, min(1, output))

class IRLineSensor:
    def __init__(self, n_sensors):
        self.n = n_sensors
        self.white = [1.0] * n_sensors
        self.black = [0.0] * n_sensors

    def calibrate(self, white_levels, black_levels):
        print("\n калибровка")
        for i in range(self.n):
            noise_w = random.uniform(-0.05, 0)
            noise_b = random.uniform(0, 0.05)
            self.white[i] = min(1.0, max(0.0, white_levels[i] + noise_w))
            self.black[i] = min(1.0, max(0.0, black_levels[i] + noise_b))
            print(f" Датчик {i+1}: белый={self.white[i]:.2f}, чёрный={self.black[i]:.2f}")

    def read_normalized(self, raw_values):
        result = []
        for i in range(self.n):
            w, b = self.white[i], self.black[i]
            value = (raw_values[i] - b) / (w - b + 1e-6)
            result.append(max(0.0, min(1.0, value)))
        return result

class MotorPair:
    def __init__(self):
        self.left = 0.0
        self.right = 0.0

    def drive(self, base_speed, diff):
        left = max(-1, min(1, base_speed - diff))
        right = max(-1, min(1, base_speed + diff))
        self.left = left
        self.right = right
        print(f" Моторы: L = {left:+.2f}, R = { right:+.2f}")

class TrackState:
    def update(self, normalized_values):
        avg = sum(normalized_values) / len(normalized_values)
        return 0.2 <= avg <= 0.8

class LineFollowerRobot:
    def __init__(self, n_sensors=5):
        self.sensor = IRLineSensor(n_sensors)
        self.pid = PIDController(0.8, 0.0, 0.2)
        self.motors = MotorPair()
        self.track = TrackState()
        self.base_speed = 0.5
        self.last_norm = [0.0] * n_sensors
        self.last_error = 0.0
        self.last_pid_out = 0.0
        self.last_on_track = False

    def calibrate(self):
        white = [1.0] * self.sensor.n
        black = [0.0] * self.sensor.n
        self.sensor.calibrate(white, black)
        return "Калибровка завершена."

    def follow_line(self, measurements, label):
        on_track_count = 0
        off_track_count = 0
        for step, obj in enumerate(measurements, 1):
            noisy = [max(0, min(1, v + random.uniform(-0.05, 0.05))) for v in obj]
            norm = self.sensor.read_normalized(noisy)
            self.last_norm = norm
            position = sum((i - (self.sensor.n - 1)/2) * (1 - norm[i]) for i in range(self.sensor.n))
            error = position / ((self.sensor.n - 1)/2)
            self.last_error = error
            pid_out = self.pid.update(error)
            self.last_pid_out = pid_out
            on_track = self.track.update(norm)
            self.last_on_track = on_track
            state = "на линии" if on_track else "убежал"
            if on_track:
                on_track_count += 1
            else:
                off_track_count += 1
            print(f"\nШаг {step}: {state}")
            print(f" Сенсоры: {[f'{v:.2f}' for v in norm]}")
            print(f" Ошибка = {error:+.2f}, PID = {pid_out:+.2f}")
            self.motors.drive(self.base_speed, pid_out)
        result = f"На линии: {on_track_count} шагов\nСошёл: {off_track_count} шагов"
        if off_track_count == 0:
            result += "\nРобот держится на линии."
        else:
            result += "\nРобот несколько раз сходил с линии."
        return result

measurements_normal = [
    [0.9, 0.6, 0.2, 0.6, 0.9],
    [0.85, 0.55, 0.25, 0.55, 0.85],
    [0.8, 0.5, 0.3, 0.5, 0.8],
    [0.9, 0.5, 0.25, 0.5, 0.9],
    [0.85, 0.55, 0.3, 0.55, 0.85],
    [0.8, 0.5, 0.25, 0.5, 0.8],
    [0.85, 0.55, 0.25, 0.55, 0.85],
    [0.9, 0.6, 0.2, 0.6, 0.9],
    [0.9, 0.55, 0.25, 0.55, 0.9],
    [0.85, 0.5, 0.3, 0.5, 0.85],
]

measurements_offline = [
    [0.9, 0.6, 0.2, 0.6, 0.9],
    [0.85, 0.55, 0.25, 0.55, 0.85],
    [0.8, 0.5, 0.3, 0.5, 0.8],
    [0.9, 0.5, 0.25, 0.5, 0.9],
    [0.6, 0.3, 0.2, 0.7, 0.9],
    [0.5, 0.25, 0.2, 0.8, 0.95],
    [0.4, 0.2, 0.2, 0.9, 1.0],
    [0.3, 0.15, 0.25, 0.95, 1.0],
    [0.9, 0.9, 0.9, 0.9, 0.9],
    [0.95, 0.95, 0.95, 0.95, 0.95],
]