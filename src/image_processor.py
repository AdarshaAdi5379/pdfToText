import cv2
import numpy as np
from PIL import Image
import config
from src.logger import get_logger

logger = get_logger()


def pil_to_cv(pil_image):
    return cv2.cvtColor(np.array(pil_image), cv2.COLOR_RGB2BGR)


def cv_to_pil(cv_image):
    return Image.fromarray(cv2.cvtColor(cv_image, cv2.COLOR_BGR2RGB))


def convert_to_grayscale(cv_image):
    return cv2.cvtColor(cv_image, cv2.COLOR_BGR2GRAY)


def apply_adaptive_threshold(gray_image):
    return cv2.adaptiveThreshold(
        gray_image,
        255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY,
        config.ADAPTIVE_THRESH_BLOCKSIZE,
        config.ADAPTIVE_THRESH_C,
    )


def remove_noise(binary_image):
    denoised = cv2.fastNlMeansDenoising(
        binary_image,
        None,
        h=config.DENOISE_H,
        templateWindowSize=7,
        searchWindowSize=21,
    )
    return denoised


def sharpen_image(image):
    kernel = np.array(config.SHARPEN_KERNEL, dtype=np.float32).reshape(3, 3)
    sharpened = cv2.filter2D(image, -1, kernel)
    return sharpened


def preprocess_image(pil_image):
    logger.debug("Starting image preprocessing...")

    cv_image = pil_to_cv(pil_image)

    gray = convert_to_grayscale(cv_image)
    logger.debug("  - Converted to grayscale")

    denoised = remove_noise(gray)
    logger.debug("  - Removed noise")

    sharpened = sharpen_image(denoised)
    logger.debug("  - Applied sharpening")

    thresholded = apply_adaptive_threshold(sharpened)
    logger.debug("  - Applied adaptive threshold")

    result_pil = cv_to_pil(thresholded)
    logger.debug("Image preprocessing complete")

    return result_pil


def preprocess_batch(images):
    return [preprocess_image(img) for img in images]
