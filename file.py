import imageio
import numpy as np
import datetime
import pathlib
import os


def get_clean_image(path):
    file = pathlib.Path(path)
    if file.suffix != "bmp":
        os.system(f"ffmpeg -i \"{file}\" current_image.bmp")


def find_sums_image(image, inverted=False, random=False, chaos=600, max_=170, min_=85):
    sums = image.sum(-1) / 765 * 255

    if random:
        sums = np.random.randint(0, 255+chaos, sums.shape)

    if inverted:
        sums = np.where(sums > max_, 0, np.where(sums > min_, 255, 0))
    else:
        sums = np.where(sums > max_, 255, np.where(sums > min_, 0, 255))

    sum_image = image.copy()
    sum_image[:, :, 0], sum_image[:, :, 1], sum_image[:, :, 2] = [sums[:, :], sums[:, :], sums[:, :]]
    return sums, sum_image


def image_sort(images, sums, vertical=False, flip_sorting_on_2nd=True):
    if vertical:
        for index, image in enumerate(images):
            images[index] = np.swapaxes(image, 0, 1)
        sums = np.swapaxes(sums, 0, 1)
    groups = []
    for row_index, row in enumerate(sums):
        for i, item in enumerate(row):
            if sums[row_index, i] == 0:
                if (i != 0) and (sums[row_index, i - 1] != 0):
                    # end group
                    groups[-1] = (groups[-1], i)

            else:

                if (i == 0) or (sums[row_index, i - 1] == 0):
                    # start group
                    groups.append(i)
                if i + 1 == len(row):
                    # end group
                    groups[-1] = (groups[-1], i)

        for group in groups:
            for image_index, image in enumerate(images):
                if flip_sorting_on_2nd and image_index == 1:
                    group = row.shape[0] - group[1], row.shape[0] - group[0]
                image[row_index, group[0]:group[1]].sort(0)

        groups = []
    if vertical:
        for index, image in enumerate(images):
            images[index] = np.swapaxes(image, 0, 1)

    return images


def main(image_cleaner=False):
    if image_cleaner:
        get_clean_image("image.png")

    original = imageio.v3.imread("current_image.bmp")
    image = original.copy()
    flipped = original[:, ::-1].copy()

    sums, sums_image = find_sums_image(image, inverted=False, random=False, chaos=600, max_=100, min_=90)
    imageio.v3.imwrite("map.jpg", sums_image)

    images = image_sort([image, flipped], sums, vertical=False, flip_sorting_on_2nd=True)
    images[1] = images[1][:, ::-1]
    ultimate = np.mean(np.array(images), axis=0)
    ultimate = ultimate.astype(np.uint8)
    images.append(ultimate)
    for i, image in enumerate(images):
        imageio.v3.imwrite(f"frames/out {str(datetime.datetime.now().time()).replace(':','.')} {i+1}.jpg", image)


main()


# image.sort(axis=0)
# imageio.v3.imwrite("bgr.bmp", image)
# imageio.v3.imwrite("rgb.bmp", image[:, :, ::-1])
#
# image_two = image.copy()
# image_two[:, :, 2], image_two[:, :, 1] = image[:, :, 1], image[:, :, 2]
# imageio.v3.imwrite("brg.bmp", image_two)
# imageio.v3.imwrite("grb.bmp", image_two[:, :, ::-1])
#
# image_two = image.copy()
# image_two[:, :, 0], image_two[:, :, 1] = image[:, :, 1], image[:, :, 0]
# imageio.v3.imwrite("gbr.bmp", image_two)
# imageio.v3.imwrite("rbg.bmp", image_two[:, :, ::-1])
#
