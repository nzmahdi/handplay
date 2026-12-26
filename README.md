# Rock Paper Scissors

A webcam game of Rock–Paper–Scissors. OpenCV reads the camera, MediaPipe Hands finds 21 landmarks on your hand, and `main.py` turns those points into a gesture. The first player to win 3 rounds wins the match.

## What the program does

`main.py` is the whole game. It has two functions and one camera loop.

### `detect_gesture`

MediaPipe returns a list of 21 landmarks. Each landmark has `x`, `y`, and `z`. In the image, a smaller `y` means the point is higher.

The function checks four fingers. A finger counts as raised when its tip is above its middle joint:

| Finger | Tip | Compared with |
| --- | --- | --- |
| Index | 8 | 6 |
| Middle | 12 | 10 |
| Ring | 16 | 14 |
| Pinky | 20 | 18 |

Those four values become a list of `1` (up) and `0` (down):

| Gesture | Finger pattern | Extra check |
| --- | --- | --- |
| Like | `[0, 0, 0, 0]` | Thumb tip (4) is above landmark 7. This starts a round. |
| Rock | `[0, 0, 0, 0]` | The thumb is not in the Like position. |
| Paper | `[1, 1, 1, 1]` | All four fingers are up. |
| Scissors | `[1, 1, 0, 0]` | Index and middle are up. Ring and pinky are down. |
| Unknown | anything else | The round is ignored and the game waits again. |

### `game`

Picks the computer move at random from Rock, Paper, and Scissors, then returns that move and the round result: `You Win`, `Robot Wins`, or `Draw`. A draw does not change the score.

### Camera loop

The loop keeps four states:

1. **waiting** — the window says `Show Like to Start`. A Like gesture starts the countdown.
2. **countdown** — you have 5 seconds. When the timer ends, the current gesture is your move.
3. **result** — your move, the computer move, and the winner stay on screen for 2 seconds. The score updates, then the game returns to waiting. At 3 points for either side, the match ends.
4. **game_over** — the window shows who won the match. Press `r` to reset the scores and play again.

On every frame the window also draws the hand skeleton, both scores, the current state, and the gesture name.

## Hand landmarks

MediaPipe Hands labels 21 points. The game uses the indexes in the table above. The diagram below is the landmark chart from the [MediaPipe Hands](https://github.com/google-ai-edge/mediapipe/blob/v0.8.10/docs/solutions/hands.md) documentation (Google, MediaPipe v0.8.10).

![MediaPipe hand landmarks, numbered 0 at the wrist through 20 at the pinky tip](images/mediapipe_hand_landmarks.png)

## Create the `.venv312` environment

`.venv312` is a folder, not a single file. It is a Python 3.12 virtual environment that holds the installed packages. This machine already has Python 3.12, which this project needs.

From the project folder:

```bash
python3.12 -m venv .venv312
source .venv312/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

`requirements.txt` is a full freeze of that environment, including OpenCV, MediaPipe, and the Jupyter packages that were installed with it. After `pip install` finishes, the folder `.venv312` is ready. Activate it again in a new terminal with:

```bash
source .venv312/bin/activate
```

Leave `.venv312` on your machine. Do not commit it. Recreate it with the commands above on another computer.

## Run the game

A webcam must be available. Camera index `0` is opened by `cv2.VideoCapture(0)`.

```bash
source .venv312/bin/activate
python main.py
```

Show your hand to the camera with the palm facing the lens. The preview is mirrored, so the hand on screen matches the hand you see in a mirror.

| Key or gesture | What it does |
| --- | --- |
| Like (thumb up, other fingers down) | Starts the 5 second countdown |
| Rock, Paper, or Scissors | Your move when the countdown ends |
| `q` | Quits and closes the window |
| `r` | After the match ends, resets the scores and starts over |

## Packages the game imports

| Import | Role |
| --- | --- |
| `cv2` (`opencv-python`) | Camera, drawing, and the game window |
| `mediapipe` | Hand detection and the 21 landmarks |
| `random` | Computer move |
| `time` | Countdown and the result pause |
