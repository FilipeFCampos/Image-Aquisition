#!/usr/bin/env python3
# -*- coding: utf-8 -*-
#
# ../ELE610/py3/funImageTools.py 
#
#  Some tools (functions) for image processing. The functions are:
#    myOpenImageFile  open image from file, or URL, and return a QImage object
#    qimage2np        convert image from QImage format to numpy 
#    np2qimage        convert image from numpy to QImage format
#    smoothFilter     returns a simple low-pass filter
#    cv2_plot         example of plotting an image using OpenCV
#    mpl_plot         example of plotting an image using matplotib.pyplot  (plt)
#
# Karl Skretting, UiS, February 2019, November 2020 (need Python 3.6 ->), June 2022
#    January 2024:  minor updates 
#    October 2025:  use mySystem.py and simplified functions
#    December 2025: added myOpenImageFile and renamed this file to funImageTools (it was myImageTools)

# Example on how to use file:
#   >>> from funImageTools import cv_plot, mpl_plot  
#   >>> from funImageTools import smoothFilter, qimage2np, np2qimage, myOpenImageFile
#   (py12) C:\..\py3>python funImageTools.py   # test

import sys
from pathlib import Path  # https://docs.python.org/3/library/pathlib.html 
import numpy as np
import matplotlib.pyplot as plt

# by KS
from mySystem import cv2Exist, qt5Exist, qt6Exist, findMyImageFile  # , pathDB
from funMyTools import is_url

if cv2Exist: 
	import cv2

if qt6Exist:
	from PyQt6.QtGui import QImage
	QImage_Format_Indexed8 = QImage.Format.Format_Indexed8
	QImage_Format_Grayscale8 = QImage.Format.Format_Grayscale8
	QImage_Format_RGB32 = QImage.Format.Format_RGB32
elif qt5Exist:
	from PyQt5.QtGui import QImage
	QImage_Format_Indexed8 = QImage.Format_Indexed8
	QImage_Format_Grayscale8 = QImage.Format_Grayscale8
	QImage_Format_RGB32 = QImage.Format_RGB32
# 
def myOpenImageFile(fName:str):   
	"""Open the image file as QImage object and return it as a QImage object
	we suppose format is given by 4 last chars of fName.lower()
	There are some special adaptions to my system here as the function findMyImageFile is
	used to locate the image on any of the computers I usually use. 
	"""
	print(f"myOpenImageFile() started, {fName=}")
	qimg = QImage()
	#
	qtReadFormats = ['.bmp', '.cur', '.gif', '.ico', 'jfif', 'jpeg', '.jpg', \
					 '.pbm', '.pgm', '.png', '.ppm', '.svg', 'svgz', '.xbm', '.xpm']
	# as given: https://doc.qt.io/qt-6/qpixmap.html#reading-and-writing-image-files 
	# 
	# URL ex: fName = "https://www.ux.uis.no/sigproc/textures/brodatz/Nat-5c_1.pgm"
	if (isinstance(fName,str) and (len(fName) > 6) and is_url(fName)):  
		import requests
		print(f"  Try to read {fName} from www using requests")
		try:
			response = requests.get(fName)
			response.raise_for_status()  # Raise error if download failed
		except requests.exceptions.HTTPError as e:
			print("  HTTP error occurred:", e)
		except requests.exceptions.RequestException as e: 
			print("  A request error occurred:", e)
		else:
			print("  Request returned a response without any error") 
			if fName[-4:].lower() in qtReadFormats:
				if qimg.loadFromData(response.content):
					info = f"  Image {fName} is loaded, (w,h) = ({qimg.width()},{qimg.height()})"
				else: 
					info = f"  Error loading response from file as a QImage object"
			elif (fName[-4:].lower() == '.ras'):
				from PIL import Image
				from io import BytesIO
				print(f"  {fName} is probably a Sun Raster image file")
				img = Image.open(BytesIO(response.content))   # Load the .ras image
				print(f"  Read (PIL) image: {img.format=}, {img.size=}, {img.mode=}")  # Display image info
				img.save("temp.png")      # Save as png file
				if qimg.load("temp.png"): 
					info = f"  Image {fName}\n  was read using requests and PIL, saved as 'temp.png', " + \
					       f"and read by QImage.load(), (w,h) = ({qimg.width()},{qimg.height()})"
				else: 
					info = f"  Error reading 'temp.png' by QImage.load()"
			else: 
				info = "  but content is probably not an image"
			#
		# end try
	else: 
		fPath = findMyImageFile(fName)   # may change directory !
		print(f"  Found '{fName}' in '{str(fPath.absolute())}'")
		if fPath.is_file():
			fName = str(fPath)   # now fName, i.e. the directory, may be different from fName as input
			if fName[-4:].lower() in qtReadFormats: 
				if qimg.load(fName): 
					info = f"  Image {fName} is loaded, (w,h) = ({qimg.width()},{qimg.height()})"  
				else: 
					info = f"  Error loading file {fName} as a QImage object"
			elif (fName[-4:].lower() == '.ras'):
				from PIL import Image
				print(f"  {fName} is probably a Sun Raster image file")
				img = Image.open(fName)   # Load the .ras image
				print(f"  Read (PIL) image: {img.format=}, {img.size=}, {img.mode=}")  # Display image info
				img.save("temp.png")      # Save as png file
				if qimg.load("temp.png"): 
					info = f"  Image {fName}\n  was read using PIL, saved as 'temp.png', and read by QImage.load()"
				else: 
					info = f"  Error reading 'temp.png' by QImage.load()"
			else:
				info = f"  File {fName} has unknown format (file extension)."
		else: 
			info = f"ImageViewFrame.myOpenImageFile() a file name of an existing file, or an URL, should be given."
		# end if
	#
	print(info)
	print(f"myOpenImageFile() ended, {fName=}")
	return qimg

def qimage2np(qimg): 
	""" convert a grayscale or RGB32 QImage object qimg to numpy image, dtype=np.uint8.
	The 3D numpy image will be BGR (but this is not checked here)
	"""
	if isinstance(qimg, QImage) and (not qimg.isNull()):
		(w, h) = (qimg.width(), qimg.height())
		# CoPilot may helt with more formats
		if (qimg.format() == QImage_Format_Grayscale8) and (w > 0) and (h > 0):
			ptr = qimg.bits()         # Get the raw bytes from the image 
			ptr.setsize(h * w)        # Ensure the correct size
			# Convert to NumPy array
			A = np.frombuffer(ptr, dtype=np.uint8).reshape((h, w))
		elif (qimg.format() == QImage_Format_RGB32) and (w > 0) and (h > 0):
			ptr = qimg.bits()             # Get the raw bytes from the image 
			ptr.setsize(h * w * 4)        # 4 bytes per pixel (ARGB32)
			# Convert to NumPy array
			A = np.frombuffer(ptr, dtype=np.uint8).reshape((h, w, 4))
			A = A[:,:,:3]  # and leave out alpha channel
		elif (w > 0) and (h > 0):
			print(f"qimage2np(): This function is not yet prepared for format {qimg.format()}")
			A = np.zeros((h,w),dtype=np.uint8)   
		else: 
			print(f"qimage2np(): No image or image has no pixels, {h=}, {w=}")
			A = np.array([], dtype=np.uint8)  
	else:
		A = np.array([], dtype=np.uint8)  
	#
	return A

def np2qimage(A):
	"""Convert numpy image of dtype=np.uint8 and ndim==2 or ndim==3 (BGR)
	to a QImage object of format Grascale8 or RGB32
	"""
	if isinstance(A, np.ndarray) and (A.dtype == np.uint8):
		print(f"np2qimage(): A has {A.ndim=}, {A.shape=}, {A.size=}")
		if (A.ndim == 2):
			height, width = A.shape
			qimg = QImage(A.data, width, height, QImage.Format.Format_Grayscale8).copy()
			# qimg = QImage(A.data, width, height, width, QImage.Format.Format_Grayscale8).copy()
		elif (A.ndim == 3) and (A.shape[2] == 3):  
			# Add alpha channel (255 = fully opaque)
			height, width = A.shape[:2]
			imgRGBA = np.zeros((height, width, 4), dtype=np.uint8)
			imgRGBA[:, :, :3] = A
			imgRGBA[:, :, 3] = 255
			# Create QImage
			qimg = QImage(imgRGBA.data, width, height, 4*width, QImage_Format_RGB32).copy()
			# qimg = QImage(imgRGBA.data, width, height, QImage_Format_RGB32).copy()
		elif (A.ndim == 3) and (A.shape[2] == 4):  
			height, width = A.shape[:2]
			qimg = QImage(A.data, width, height, 4*width, QImage_Format_RGB32).copy()
		else:
			print("np2qimage(): given argument A is not 2D (grayscale) or 3D (RGB)")
			qimg = QImage()
		#
	else:
		print("np2qimage(): given argument A is not a numpy array of dtype np.uint8")
		qimg = QImage()
	#
	return qimg

def smoothFilter(len=3):
	"""Return a small simple low-pass FIR filter with given length (3,5,7 or 9)
	"""
	if (len == 3):
		a = np.array([1,2,1])/4
	elif (len == 5):
		a = np.array([1,4,6,4,1])/16
	elif (len == 7):
		a = np.array([1,4,6,6,6,4,1])/28
	elif (len == 9):
		a = np.array([1,4,6,8,8,8,6,4,1])/46
	else:			
		a = np.array([1,2,1])/4
	#
	return a 

def cv_plot(img, title=''):
	""" plot image (using OpenCV) 
	use:  cv_plot(img, title='')
	"""
	if not isinstance(img, np.ndarray):
		print( 'Arg 1 is not ndarray, i.e. not an image.' )
		return
	#end if
	#
	if cv2Exist:
		# this and cv2.namedWindow(..) gives error Aug 2020
		cv2.imshow(title,img)
		print( 'Close image-window or press a key to continue.' )
		cv2.waitKey()  # wait until a key is pressed
		# k = cv2.waitKey(0) & 0xFF    # returned value k is NoneType ??
		# print( f"key number {k} ({ord(k)}) was pressed." )
		cv2.destroyAllWindows()
	else:
		print( 'cv_plot() function need cv2 to be installed.' )
	return 

def mpl_plot(img, title='', fsize=(8,6)):
	""" plot image (using matplotlib.pyplot)
	title may be given, fsize (w,h) is given in inches, each inch 100 pixel
	ex:  mpl_plot(img[:,:,[2,1,0]], title='')    # display BGR image
	"""
	if not isinstance(img, np.ndarray):
		print( 'Arg 1 is not ndarray, i.e. not an image.' )
		return
	#end if
	#
	(fig, ax) = plt.subplots(num=1, figsize=fsize, dpi=100, facecolor='w', edgecolor='k')
	ax.axis('off')
	if (img.ndim == 3):   # assume RGB 
		ax.imshow( img )
		if not len(title):
			title = f"RGB-image of {str(img.dtype)}, height x width is {img.shape[0]}x{img.shape[1]}" 
	if (img.ndim == 2): 
		if (img.dtype == 'uint8'):
			ax.imshow( img, plt.cm.gray )
		if (img.dtype == 'int16'):
			ax.imshow( img, plt.cm.bwr )
		if not len(title):
			title = f"Grayscale image of {str(img.dtype)}, height x width is {img.shape[0]}x{img.shape[1]}"
	#endif 
	plt.title( title )
	plt.show(block = True)     
	return



# ---------------- test --------------
def testSome():
	"""Simple function for testing some functions in this file.
	"""
	print("funImageTools.py: testSome()  # test some functions in this file")
	print("Test smoothFilter()")
	b = smoothFilter(5)
	if isinstance(b, np.ndarray):
		print( f"  smoothFilter(5) return b as np.ndarray of {b.dtype.name}, shape {str(b.shape)}" ) 
		print( "  returned values are: (" + " ".join([f"{x:.4f}" for x in b]) + ")" )
	# old string format: "  returned values are: (" + len(b)*" %.4f " % tuple(b) + ")"
	# new string format: "  returned values are: (" + " ".join([f"{x:.4f}" for x in b]) + ")"
	# or the simple way: f"  returned values are: {str(tuple(b))}"
	#
	B = np.array([[0,0,0,0,10,100,10,0,0,0,255,255],
	              [0,0,0,0,10,100,10,0,0,0,255,255],
	              [0,0,0,0,10,100,10,0,0,0,255,255],
	              [10,10,10,10,20,110,20,10,10,10,255,255],
	              [100,100,100,100,110,200,110,100,100,100,255,255],
	              [10,10,10,10,20,110,20,10,10,10,255,255],
	              [0,0,0,0,10,100,10,0,0,0,255,255],
	              [0,0,0,0,10,100,10,0,0,0,255,255],
	              [0,0,0,0,10,100,10,0,0,0,255,255]],dtype=np.uint8)   # 9x12
	#
	if isinstance(B, np.ndarray):
		print(f"  B is np.ndarray of {B.dtype.name}, shape {B.shape}.") 
	else:
		print("  B is NOT np.ndarray") 
	#
	print("Make qim from B using np2qimage")
	qim = np2qimage(B)
	if isinstance(qim, QImage) and (not qim.isNull()):
		print( (f"  the returned qim has format {qim.format()}," + 
				f" height {qim.height()} and width {qim.width()}") ) 
	else:
		print(f"  qim = np2qimage(B)  -> {str(qim)=}")
	#
	print( "Make numpy.ndarray C from qim using qimage2np" )
	C = qimage2np(qim)
	if isinstance(C, np.ndarray):
		print( f"  C is np.ndarray of {C.dtype.name}, shape {C.shape}." ) 
	#
	print("Test if C == B and this is " + ("True" if (C == B).all() else "NOT True"))
	#
	C = np.zeros((9,12,3), dtype=np.uint8)
	C[:,:,0] = B
	C[:,:,1] = B
	C[:,:,2] = B
	x,y = 4,2
	C[y,x,:] = [240,120,25]   # more red than blue
	if isinstance(C, np.ndarray):
		print(f"  C is updated to be np.ndarray of {C.dtype.name}, shape {C.shape}.") 
		print(f"  C[{y=}, {x=}, :] = {C[y,x,:]} (r,g,b)")
	else:
		print("  C is NOT np.ndarray") 
	#
	print("Make qim from C using np2qimage")
	qim = np2qimage(C)
	if isinstance(qim, QImage) and (not qim.isNull()):
		print( (f"  the returned qim has format {qim.format()}," + 
				f" height {qim.height()} and width {qim.width()}") ) 
		col = qim.pixelColor(x, y)
		(r,g,b,a) = (col.red(), col.green(), col.blue(), col.alpha())
		print(f"  For pixel (x,y) = ({x},{y}):  (r,g,b,a) = ({r},{g},{b},{a})" )
	else:
		print(f"  qim = np2qimage(C)  -> {str(qim)=}")
	#
	print( "Make numpy.ndarray D from qim using qimage2np" )
	D = qimage2np(qim)
	if isinstance(D, np.ndarray):
		print( f"  D is np.ndarray of {D.dtype.name}, shape {D.shape}." ) 
	#
	print("Test if D == C and this is " + ("True" if (D == C).all() else "NOT True"))
	#
	imFile = "kart1.png"
	if Path(imFile).is_file():
		print(f"Open file {imFile} as QImage object")
		qim = QImage(imFile)
		if isinstance(qim, QImage) and (not qim.isNull()):
			print(f"The image qim has format {qim.format()}, height {qim.height()} and width {qim.width()}") 
			print(f"This can be converted to RGB32 and the to numpy")
			qim = qim.convertToFormat(QImage_Format_RGB32)
			print(f"The converted image qim has format {qim.format()}, height {qim.height()} and width {qim.width()}") 
			A = qimage2np(qim)
			if isinstance(A, np.ndarray):
				print( f"  A is np.ndarray of {A.dtype.name}, shape {A.shape}." ) 
	#
	return

# This is the standard boilerplate that calls the main() function.
if __name__ == '__main__':
	testSome()

