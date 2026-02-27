import numpy as np
import cv2
from funImageTools import mpl_plot, cv_plot
#
A = np.zeros((300,400),dtype=np.uint8)
A = cv2.line(A, (10,10), (10,50), 255)
A = cv2.rectangle(A, (20,10), (50,60), 255, thickness=-1)
A = cv2.ellipse(A, (120,50), (40,40), angle=360, \
startAngle=0, endAngle=360, color=255, thickness=2)
#
(cx,cy,r) = (100,200,40)
yRange = np.arange( np.floor(cy-r-1.0), np.ceil(cy+r+1.0001), 1.0)
xRange = np.arange( np.floor(cx-r-1.0), np.ceil(cx+r+1.0001), 1.0)
yD2 = np.power(abs(yRange + 0.5 - cy), 2)
xD2 = np.power(abs(xRange + 0.5 - cx), 2)
xyD = np.sqrt(np.dot(yD2.reshape(len(yD2),1), np.ones((1,len(xD2)))) +
np.dot(np.ones((len(yD2),1)), xD2.reshape(1,len(xD2))))
#
for y in range(len(yD2)):
    for x in range(len(xD2)):
        b = xyD[y,x]
        if (b < (r-0.7)):
            xyD[y,x] = 255
        elif (b > (r+0.7)):
            xyD[y,x] = 0
        else: # r-0.7 < b < r+0.7, 0 < r+0.7-b < 1.4
            xyD[y,x] = int(np.floor(182.1*(r+0.7-b)))
#
A[int(yRange[0]):int(yRange[-1]+1),int(xRange[0]):int(xRange[-1]+1)] = xyD
mpl_plot(A, 'Gray scale image with some more shapes')