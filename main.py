
import cv2
import mediapipe as mp
import random
import time


# Detect which fingers are raised
def detect_gesture(landmark):
    fingers = [
        #1 if landmark[4].y < landmark[2].y else 0 ,
        1 if landmark[8].y < landmark[6].y else 0,
        1 if landmark[12].y < landmark[10].y else 0,
        1 if landmark[16].y < landmark[14].y else 0,
        1 if landmark[20].y < landmark[18].y else 0
    ]

    if fingers == [0, 0, 0, 0] and landmark[4].y < landmark[7].y:
        return "Like"

    if fingers == [0, 0, 0, 0]:
        return "Rock"

    elif fingers == [1, 1, 1, 1]:
        return "Paper"

    elif fingers == [1, 1, 0, 0]:
        return "Scissors"

    return "Unknown"


# Play one round of the game
def game(player_move):
    moves = ["Rock", "Paper", "Scissors"]
    robot_move = random.choice(moves)

    if player_move == robot_move:
        result = "Draw"

    elif (
        (player_move == "Rock" and robot_move == "Scissors") or
        (player_move == "Paper" and robot_move == "Rock") or
        (player_move == "Scissors" and robot_move == "Paper")
    ):
        result = "You Win"

    else:
        result = "Robot Wins"

    return robot_move, result


# Score and timing variables
user_score = 0
robot_score = 0

game_state = "waiting"

countdown = 5
countdown_start = 0
result_start = 0

remaining = countdown

player_move = ""
robot_move = ""
round_result = ""

mp_drawing = mp.solutions.drawing_utils
mp_hands = mp.solutions.hands

cap = cv2.VideoCapture(0)


with mp_hands.Hands(
    min_detection_confidence=0.8,
    min_tracking_confidence=0.5
) as hands:

    while cap.isOpened():

        ret, frame = cap.read()

        if not ret:
            break

        image = cv2.flip(frame, 1)

        rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        rgb_image.flags.writeable = False

        results = hands.process(rgb_image)

        rgb_image.flags.writeable = True

        gesture = "Unknown"

        if results.multi_hand_landmarks:

            for hand in results.multi_hand_landmarks:

                mp_drawing.draw_landmarks(
                    image,
                    hand,
                    mp_hands.HAND_CONNECTIONS
                )

                gesture = detect_gesture(hand.landmark)

        current_time = time.monotonic()

        # Waiting to start the game
        if game_state == "waiting":

            if gesture == "Like":
                game_state = "countdown"
                countdown_start = current_time

        # Countdown 
        elif game_state == "countdown":

            elapsed = current_time - countdown_start
            remaining = max(0, countdown - int(elapsed))

            if elapsed >= countdown:

                if gesture in ["Rock", "Paper", "Scissors"]:

                    player_move = gesture

                    robot_move, round_result = game(player_move)

                    if round_result == "You Win":
                        user_score += 1

                    elif round_result == "Robot Wins":
                        robot_score += 1

                    game_state = "result"
                    result_start = current_time

                else:
                    game_state = "waiting"

        # Show the result
        elif game_state == "result":

            if current_time - result_start >= 2:

                if user_score >= 3 or robot_score >= 3:
                    game_state = "game_over"

                else:
                    game_state = "waiting"

        # End of the game
        elif game_state == "game_over":

            if user_score >= 3:
                final_message = "YOU WON THE GAME!"

            else:
                final_message = "ROBOT WON THE GAME!"

            cv2.putText(
                image,
                final_message,
                (50, 200),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0, 255, 0),
                3
            )

        # Show the score
        cv2.putText(
            image,
            f"Player: {user_score}",
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (255, 255, 255),
            2
        )

        cv2.putText(
            image,
            f"Robot: {robot_score}",
            (20, 80),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (255, 255, 255),
            2
        )

        # Show the game status
        if game_state == "waiting":

            message = "Show Like to Start"

        elif game_state == "countdown":

            message = f"Get Ready: {remaining}"

        elif game_state == "result":

            message = f"{player_move} vs {robot_move} -----> {round_result}"

        else:

            message = "Press R to Restart"

        cv2.putText(
            image,
            message,
            (20, 130),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 255, 255),
            2
        )

        # Show the detected gesture as text
        cv2.putText(
            image,
            f"Gesture: {gesture}",
            (20, 170),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255, 255, 255),
            2
        )

        cv2.imshow("Rock Paper Scissors", image)

        # Quit the game, or press the restart key
        key = cv2.waitKey(1) & 0xFF

        if key == ord("q"):
            break

        if key == ord("r") and game_state == "game_over":

            user_score = 0
            robot_score = 0

            game_state = "waiting"

            player_move = ""
            robot_move = ""
            round_result = ""


cap.release()
cv2.destroyAllWindows()
