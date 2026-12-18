
import screen_brightness_control as sbc


def get_brightness():

    try:
        values = sbc.get_brightness()

        if not values:
            raise RuntimeError("No compatible display found.")

        return int(values[0])

    except Exception as error:
        raise RuntimeError(
            f"Unable to read screen brightness: {error}"
        )


def increase_brightness():

    current = get_brightness()

    new_value = min(100, current + 5)

    try:
        sbc.set_brightness(new_value)

        return f"Brightness increased to {new_value}%"

    except Exception as error:
        raise RuntimeError(
            f"Unable to increase brightness: {error}"
        )


def decrease_brightness():

    current = get_brightness()

    new_value = max(0, current - 5)

    try:
        sbc.set_brightness(new_value)

        return f"Brightness decreased to {new_value}%"

    except Exception as error:
        raise RuntimeError(
            f"Unable to decrease brightness: {error}"
        )


if __name__ == "__main__":

    try:
        print("Current brightness:", get_brightness(), "%")

        print(increase_brightness())

    except Exception as error:
        print("Brightness test failed:", error)
