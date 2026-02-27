import cv2
from funImageTools import cv_plot, mpl_plot
img = cv2.imread( "chess_pattern.jpg" ) # filename is a string with the name of the file
print( f"{img.dtype = }, {img.size = }, {img.ndim = }, {img.shape = }" )
mpl_plot(img, 'The chessboard pattern')
cv_plot(img, 'The chessboard pattern')
