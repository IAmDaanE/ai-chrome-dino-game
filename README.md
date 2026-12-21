# Chrome Dino Game AI

Built with a neuroevolution algorithm using [my very own bare-bones-neat library](https://github.com/IAmDaanE/bare-bones-neat).

![Demo](assets/inference_screenrecording.gif)

*this is not a timelapse*

---

## About the Project

This repo contains the environments, the training script and also inference.py where you can load the saved model and see how it performs.

The input to the neural network is how far the next obstacle is, how high the next obstacle is and the game speed. All normalized off course. The network then chooses between 3 options: duck, jump or just continue going straight. This worked remarkably well, after fixing the usual bugs the model instantly just performed very well from the **2nd**(!) generation.

The training and inference visualizations are part of the barebones_neat library.

## Getting Started

**Requires:** Python 3.11 - 3.13

Always install the needed packages first, preferably in a venv.
```
pip install -r requirements.txt
```

### Training a Model

1. Change the hyperparameters in train.py

2. Run the training, replace the string with the path to the folder where your model will be saved.

```
python src/train.py "models/v2"
```

3. Press Ctrl + C when you are satisfied with the agents' behaviour during training to stop it and save the model

### Running the Inference

Run this command and watch what the resulting network looks like and how the model behaves. Replace the string with the path to the saved model.

```
python src/inference.py "models/v1"
```

## License

This project is open-source and available under the MIT License.
