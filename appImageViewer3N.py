#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 
# ../ELE610/py3/appImageViewer3.py 
#
#  Extends appImageViewer1 (or 2) by adding Camera menu and other ELE610 tasks, that is
#  some skeleton methods for what to do in ELE610 assignments are
#  implemented here, these can (and should) be further developed.
#  The methods that should make it possible to capture a single image are collected in
#     Camera menu has actions for: Camera On, Print Camera info, Get One Image, and Camera Off
#     ELE610 menu is prepared for som of the tasks to do
#  Program tested using IDS XS camera (the small one at UiS, the larger one is CP)
#
#  This program can capture an image from an IDS camera attached to the USB-port
#  of the computer. It requires IDS pyueye package: https://pypi.org/project/pyueye/ 
#  The latest (november 2025) version of the PyuEye Python package from IDS Imaging is version 4.96.952, 
#  released on June 28, 2022. This version is available on PyPI and is compatible with the IDS Software Suite

# Karl Skretting, UiS, November 2018, February 2019, November 2020, June 2022
#   August 2024, make it possible to run with or without cv2 and Qt6 or Qt5
#   November 2025 Use mySystem.py, Qt mainly from appImageViewer1.py

# Example on how to use file:
# (C:\...\Anaconda3) C:\..\py3>activate py12
# (py12) C:\..\py3>python appImageViewer3.py
# (py12) C:\..\py3>python appImageViewer3.py rutergray.png

_appFileName = "appImageViewer3"
_author = "Karl Skretting, UiS" 
_version = "2025.11.11" 

import sys
import numpy as np 

from mySystem import cv2Exist, qt5Exist, qt6Exist

# ELE610 students will need cv2, and perhaps also more functions (from Qt or other packages)
if cv2Exist: 
	import cv2
# Qt 
if qt6Exist:              # https://doc.qt.io/qt-6/classes.html
	from PyQt6.QtCore import Qt, QT_VERSION_STR
	from PyQt6.QtGui import QAction, QImage
	from PyQt6.QtWidgets import QApplication, QMainWindow
elif qt5Exist:            # https://doc.qt.io/qt-5/classes.html
	from PyQt5.QtCore import Qt, QT_VERSION_STR
	from PyQt5.QtWidgets import QAction, QApplication, QMainWindow
	from PyQt5.QtGui import QImage
else:
	print("Importing Qt failed.")
	raise ImportError( f"{_appFileName}: Requires PyQt6 or PyQt5." )
#
# IDS Camera software
try:
	from pyueye import ueye   # see https://pypi.org/project/pyueye/ 
	from pyueye_example_camera import Camera
	from pyueye_example_utils import ImageData, ImageBuffer, uEyeException  # FrameThread, 
	ueyeExist = True
except ImportError:
	ueye_error = f"{_appFileName}: IDS pyueye (camera-) packages were not correctly loaded" 
	print(ueye_error + "\nProgram can still be used, but camera options are disabled.")
	# raise ImportError(ueye_error)
	ueyeExist = False   # --> may run program even without pyueye, it will then be much like appImageViewer1
	ImageData = None
#end try, import pyueye
#
# by KS (UiS) 
from appImageViewer1 import MainWindow as inheritedMainWindow 
from funImageTools import np2qimage, qimage2np
#
# Matplot and Numpy
import matplotlib.pyplot as plt
from matplotlib.backends.backend_agg import FigureCanvasAgg
import numpy as np
#
# Image rotation
import imutils

class MainWindow(inheritedMainWindow):  
	"""MainWindow class for this image viewer is inherited from another image viewer.
	"""
	def __init__(self, fName="", parent=None):
		# need these two variables before super().__init__() as it calls setMenuItems 
		# which is as defined below, i.e. self.camOn is used.
		self.cam = None
		self.camOn = False
		#
		super().__init__(fName, parent)  # use inherited __init__ with extension as follows
		# 
		self.appFileName = _appFileName              # change this from super()
		if self.image.isNull(): 
			self.setWindowTitle(self.appFileName)    # and the Window title
		else:
			self.setWindowTitle( f"{self.appFileName} : {fName}" ) 
		# 
		return
	
	def initMenu(self):
		"""Initialize Camera menu, extends initMenu in super()
		"""
		super().initMenu()
		a = self.qaCameraOn = QAction('Camera on', self)
		a.triggered.connect(self.cameraOn)
		a = self.qaCameraInfo = QAction('Print camera info', self)
		a.triggered.connect(self.printCameraInfo)
		a = self.qaGetOneImage = QAction('Get one image', self)
		a.setShortcut('Ctrl+N')
		a.triggered.connect(self.getOneImage)
		a = self.qaCameraOff = QAction('Camera off', self)
		a.triggered.connect(self.cameraOff)
		#
		a = self.qaIA142 = QAction( "IA 1.4.2", self)
		a.triggered.connect(self.ia142)
		a.setToolTip("IA 1.4.2")
		#
		a = self.qaCorners = QAction( "Find corners", self)
		a.triggered.connect(self.findCorners)
		a.setToolTip("Find Corners")
		#
		a = self.qaRotate = QAction( "Rotate Image", self)
		a.triggered.connect(self.rotateImage)
		a.setToolTip("Rotate image by degrees around center (TODO)")
		#
		a = self.qaIA143 = QAction( "IA 1.4.3", self)
		a.triggered.connect(self.ia143)
		a.setToolTip("IA 1.4.3")
		#
		a = self.qaToHistogram = QAction( "To histogram", self)
		a.triggered.connect(self.toHistogram)
		a.setToolTip("Convert image to histogram")
		#
		a = self.qaToGray = QAction( "To gray scale", self)
		a.triggered.connect(self.toGray)
		a.setToolTip("Convert image to gray scale")
		#
		a = self.qaFindDices = QAction( "Find dices", self)
		a.triggered.connect(self.findDices)
		a.setToolTip("Find dices (TODO)")
		a = self.qaFindEyes = QAction( "Find dice eyes", self)
		a.triggered.connect(self.findEyes)
		a.setToolTip("Find eyes for each dice (TODO)")
		#
		a = self.qaFindDisk = QAction('Find disk', self)
		a.triggered.connect(self.findDisk)
		a.setToolTip("Find disk using cv2.HoughCircles (TODO)")
		a = self.qaFindRedSector = QAction('Find red sector', self)
		a.triggered.connect(self.findRedSector)
		a.setToolTip("Find angle for red sector center (TODO)")
		a = self.qaFindSpeed = QAction('Find speed', self)
		a.triggered.connect(self.findSpeed)
		a.setToolTip("Find speed for rotating disk (TODO)")
		#
		camMenu = self.mainMenu.addMenu('Camera')
		camMenu.addAction(self.qaCameraOn)
		camMenu.addAction(self.qaCameraInfo)
		camMenu.addAction(self.qaGetOneImage)
		camMenu.addAction(self.qaCameraOff)
		#
		ele610Menu = self.mainMenu.addMenu('ELE610')
		ele610Menu.addAction(self.qaIA142)
		ele610Menu.addAction(self.qaIA143)
		ele610Menu.addAction(self.qaToGray)
		ele610Menu.addAction(self.qaToHistogram)
		ele610Menu.addAction(self.qaCorners)
		ele610Menu.addAction(self.qaRotate)
		ele610Menu.addSeparator()
		ele610Menu.addAction(self.qaFindDices)
		ele610Menu.addAction(self.qaFindEyes)
		ele610Menu.addSeparator()
		ele610Menu.addAction(self.qaFindDisk)
		ele610Menu.addAction(self.qaFindRedSector)
		ele610Menu.addAction(self.qaFindSpeed)
		return
	
	def setMenuItems(self):
		"""Enable/disable menu items as appropriate by extending super().setMenuItems
		"""
		super().setMenuItems()
		isOK = not (self.image.isNull() or self.rubberBandActive)  # what is needed for most actions 
		self.qaCameraOn.setEnabled(ueyeExist and (not self.camOn))
		self.qaCameraInfo.setEnabled(ueyeExist and self.camOn)
		self.qaGetOneImage.setEnabled(ueyeExist and self.camOn)
		self.qaCameraOff.setEnabled(ueyeExist and self.camOn)
		#
		self.qaIA142.setEnabled(cv2Exist)
		self.qaCorners.setEnabled(isOK)   
		self.qaRotate.setEnabled(isOK)   
		#
		self.qaFindDices.setEnabled(isOK)   
		self.qaFindEyes.setEnabled(isOK)  
		#
		self.qaFindDisk.setEnabled(isOK)   
		self.qaFindDisk.setEnabled(isOK)   
		self.qaFindDisk.setEnabled(isOK)
		return
		
	# 
	def showCameraImage(self, image_data:ImageData):
		"""Copy an image from camera memory to self.image, via a numpy array,
		and then show the image on scene
		"""
		tempImage = image_data.as_1d_image()  
		if np.min(tempImage) != np.max(tempImage):
			A = np.copy(tempImage[:,:,[2,1,0]])  # or [0,1,2] ??  RGB or BGR ??
			print(f"showCameraImage(): A is an ndarray of {A.dtype.name}, shape {str(A.shape)}.") 
		else: 
			A = np.array([])
			print("showCameraImage(): the ImageData object is not as it should be.")  
		#end if 
		image_data.unlock()  # important action
		#
		if (A.size > 0): # ok 
			self.prevImage = self.image
			self.image = np2qimage(A)
			self.showImageOnScene()
			self.setWindowTitle(f"{self.appFileName} : Camera image" ) 
			self.status.setText(f"Image from camera: (w,h) = ({self.image.width()},{self.image.height()})")
			self.scaleOne()
		else:  # empty image A
			print("showCameraImage(): no image in buffer " + str(imBuf))
		#
		return 
		
	# Methods for actions on the Camera-menu
	def cameraOn(self):
		"""Turn IDS camera on.
		I have only tested this on the small IDS XS camera used i IA2 and IA3.
		Perhaps a modified function is needed for the CP camera used in IA4.
		"""
		if ueyeExist and (not self.camOn):
			try:
				self.cam = Camera()
				self.cam.init() 
				self.cam.set_colormode(ueye.IS_CM_BGR8_PACKED)
				# This function is currently not supported by the camera models USB 3 uEye XC and XS.
				self.cam.set_aoi(0, 0, 720, 1280)  # but this is the size used
				self.cam.alloc(3)  # argument is number of buffers
				self.camOn = True
				print( f"{self.appFileName}: cameraOn() Camera started ok" )
			except uEyeException as e:
				print(f"{self.appFileName}: cameraOn() Caught camera error: {e}")
				print("  Typically gives error 212 when camera is not connected (not present)")
				self.camOn = False
			#
			self.setMenuItems()
		#
		return
	
	def printCameraInfo(self):
		"""Print some information on camera.
		I have only tested this on the small IDS XS camera used i IA2 and IA3.
		Perhaps a modified function is needed for the CP camera used in IA4.
		"""
		if ueyeExist and self.camOn:
			print("printCameraInfo(): print (test) state and settings.")
			# just set a camera option (parameter) even if it is not used here
			d = ueye.double()
			# d1 = ueye.double() 
			# d2 = ueye.double()
			ui1 = ueye.uint()
			retVal = ueye.is_SetFrameRate(self.cam.handle(), 2.0, d)
			if retVal == ueye.IS_SUCCESS:
				print(f"  frame rate set to                      {float(d):8.3f} fps")
			retVal = ueye.is_Exposure(self.cam.handle(), 
			                          ueye.IS_EXPOSURE_CMD_GET_EXPOSURE_DEFAULT, d, 8)
			if retVal == ueye.IS_SUCCESS:
				print(f"  default setting for the exposure time  {float(d):8.3f} ms")
			retVal = ueye.is_Exposure(self.cam.handle(), 
			                          ueye.IS_EXPOSURE_CMD_GET_EXPOSURE_RANGE_MIN, d, 8)
			if retVal == ueye.IS_SUCCESS:
				print(f"  minimum exposure time                  {float(d):8.3f} ms")
			retVal = ueye.is_Exposure(self.cam.handle(), 
			                          ueye.IS_EXPOSURE_CMD_GET_EXPOSURE_RANGE_MAX, d, 8)
			if retVal == ueye.IS_SUCCESS:
				print(f"  maximum exposure time                  {float(d):8.3f} ms")
			#
			retVal = ueye.is_GetImageInfo(self.cam.handle())
			if retVal == ueye.IS_SUCCESS:
				print(f"  image info: width = {retVal.width}, height = {retVal.height}, bits per pixel = {retVal.bits}")
			retVal = ueye.is_ColorTemperature(self.cam.handle(), ueye.IS_COLTEMP_CMD_GET_COLOR_TEMPERATURE, ui1, 4)
			if retVal == ueye.IS_SUCCESS:
				print(f"  color temperature is                   {ui1} K")
			retVal = ueye.is_GetSensorInfo(self.cam.handle())
			if retVal == ueye.IS_SUCCESS:
				print(f"  sensor info: name = {retVal.strSensorName.decode('utf-8')}, serial number = {retVal.strSerialNumber.decode('utf-8')}")
			retVal = ueye.is_GetSensorInfo(self.cam.handle())
   			#
			print(f"  sys.getsizeof(d) returns   {sys.getsizeof(d)}  (??)")
			print(f"  sys.getsizeof(ui1) returns {sys.getsizeof(ui1)}  (??)")
			retVal = ueye.is_Focus(self.cam.handle(), ueye.FDT_CMD_GET_CAPABILITIES, ui1, 4)
			if ((retVal == ueye.IS_SUCCESS) and (ui1 & ueye.FOC_CAP_AUTOFOCUS_SUPPORTED)):
				print( "  autofocus supported" )
			if retVal == ueye.IS_SUCCESS:
				print(f"  is_Focus() is success          ui1 = {ui1}")
			else:
				print(f"  is_Focus() is NOT success   retVal = {retVal}")
			fZR = ueye.IS_RECT()   # may be used to set focus ??
			retVal = ueye.is_Focus(self.cam.handle(), ueye.FOC_CMD_SET_ENABLE_AUTOFOCUS, ui1, 0)
			if retVal == ueye.IS_SUCCESS:
				print(f"  is_Focus( ENABLE ) is success      ")
			retVal = ueye.is_Focus(self.cam.handle(), ueye.FOC_CMD_GET_AUTOFOCUS_STATUS, ui1, 4)
			if retVal == ueye.IS_SUCCESS:
				print(f"  is_Focus( STATUS ) is success  ui1 = {ui1}")
			# There may be some trouble setting exposure time
			retVal = ueye.is_Exposure(self.cam.handle(), ueye.IS_EXPOSURE_CMD_GET_EXPOSURE, d, 8)
			if retVal == ueye.IS_SUCCESS:
				print(f"  currently set exposure time            {float(d):8.3f} ms")
			d =  ueye.double(5.0)
			retVal = ueye.is_Exposure(self.cam.handle(), ueye.IS_EXPOSURE_CMD_SET_EXPOSURE, d, 8)
			if retVal == ueye.IS_SUCCESS:
				print(f"  tried to changed exposure time to      {float(d):8.3f} ms")
			retVal = ueye.is_Exposure(self.cam.handle(), ueye.IS_EXPOSURE_CMD_GET_EXPOSURE, d, 8)
			if retVal == ueye.IS_SUCCESS:
				print(f"  currently set exposure time            {float(d):8.3f} ms")
			#
		return
		
	def getOneImage(self):
		"""Get one image from IDS camera.
		There may be a better way to get one image, here image may be out of focus, 
		and perhaps this is done more as video should be captured.
		In ELE610 the students should try to improve this function, 
		and make another function to capture video.
		Also, I only tested this on the small IDS XS camera used i IA2 and IA3.
		Perhaps a modified function is needed for the CP camera used in IA4.
		"""
		if ueyeExist and self.camOn:
			print(f"{self.appFileName}: getOneImage() try to capture one image")
			imBuf = ImageBuffer()  # used to get return pointers
			self.cam.freeze_video(True)
			retVal = ueye.is_WaitForNextImage(self.cam.handle(), 1000, imBuf.mem_ptr, imBuf.mem_id)
			if retVal == ueye.IS_SUCCESS:
				print(f"  ueye.IS_SUCCESS: image buffer id = {imBuf.mem_id}")
				self.showCameraImage( ImageData(self.cam.handle(), imBuf) )  # copy image_data 
			else: 
				self.setWindowTitle("{self.appFileName}: getOneImage() error retVal = {retVal}")
			#end if
			self.setMenuItems()
		#
		return
		
	def cameraOff(self):
		"""Turn IDS camera off and print some information.
		I have only tested this on the small IDS XS camera used i IA2 and IA3.
		Perhaps a modified function is needed for the CP camera used in IA4.
		"""
		if ueyeExist and self.camOn:
			self.cam.exit()
			self.camOn = False
			self.setMenuItems()
			print( f"{self.appFileName}: cameraOff() Camera stopped ok" )
		return
	
	# ELE610 functions
	def ia142(self):
		"""make image as in ELE610 assignment IA 1.4.2
		"""
		if cv2Exist:
			A = np.zeros((300,400,3),dtype=np.uint8)   # a BGR image
			# some shapes 
			A = cv2.line(A, (10,10), (10,290), [250,10,10])   # blue line
			A = cv2.rectangle(A, (30,10), (60,90), [10,250,10], thickness=-1)  # green rectangle
			A = cv2.ellipse(A, (120,50), (40,40), angle=360, startAngle=0, endAngle=360, color=[10,10,255], thickness=2) # red circle
			# and a white circle 
			(cx,cy,r) = (250,120,60)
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
					else:     # r-0.7 < b < r+0.7,   0 < r+0.7-b < 1.4
						xyD[y,x] = int(np.floor(182.1*(r+0.7-b)))
			#
			A[int(yRange[0]):int(yRange[-1]+1),int(xRange[0]):int(xRange[-1]+1),0] = xyD
			A[int(yRange[0]):int(yRange[-1]+1),int(xRange[0]):int(xRange[-1]+1),1] = xyD
			A[int(yRange[0]):int(yRange[-1]+1),int(xRange[0]):int(xRange[-1]+1),2] = xyD
			# display the image A
			self.image = np2qimage(A) 
			self.setWindowTitle( f"{self.appFileName}: Simple image IA 1.4.2 ")
			self.status.setText(f"Image IA 1.4.2, (w,h) = ({self.image.width()},{self.image.height()})")
			self.showImageOnScene()
			self.setMenuItems()
			#
		return
	
	def ia143(self):
		"""make image as in ELE610 assignment IA 1.4.3
		"""
		if cv2Exist:
			A = np.zeros((300,400),dtype=np.uint8)
			for i in range(40):
				A = cv2.ellipse(A, (140,90), (i,i), angle=360, startAngle=0, endAngle=360, color=255, thickness=-1) # circle
			
			A = cv2.rectangle(A, (250,50), (350,100), 255, thickness=-1) # filled rectangle
			A = cv2.line(A, (100,200), (200,250), 255) # line
			
			for i in range(250, 350):
				A = cv2.line(A, (300, 163), (i, 250), 255)
   	
			self.image = np2qimage(A) 
			self.setWindowTitle( f"{self.appFileName}: Simple image IA 1.4.3 ")
			self.status.setText(f"Image IA 1.4.3, (w,h) = ({self.image.width()},{self.image.height()})")
			self.showImageOnScene()
			self.setMenuItems()
			#
		return

	def toGray(self):
		"""Convert the current image into a gray scale image
		and copy (move) it back to current image 
		"""
		if (self.image.isNull()) or (self.image.format() == QImage.Format.Format_Grayscale8):
			print( "toGray(): self.image is empty or a gray scale image." )
		else:
			print( "toGray(): self.image should be converted to a gray scale image." )
			self.prevImage = self.image.copy() 
			self.image.convertTo(QImage.Format.Format_Grayscale8)
			self.showImageOnScene()
			self.setWindowTitle( f"{self.appFileName}: Grayscale image" )
			self.status.setText(f"Grayscale image, (w,h) = ({self.image.width()},{self.image.height()})")
			self.setMenuItems()
		#
		return

	def toHistogram(self):
		"""Convert the current image into a histogram image
		and copy (move) it back to current image 
		"""
		#if self.image.format() != QImage.Format.Format_Grayscale8:
		#	self.toGray()

		self.prevImage = self.image.copy()
		arr = self.QImageToNP()
		print(f"hist is of type {arr.dtype.name}, shape {str(arr.shape)}.")
		hist = cv2.calcHist([arr], [0], None, [256], [0,256])
		hist = self.plotToQImage(hist)
		self.image = hist

		self.showImageOnScene()
		self.setWindowTitle( f"{self.appFileName}: Histogram image" )
		#
		return

	def plotToQImage(self, data) -> QImage:
		"""
		Plots a 1D numpy array and returns the plot as a QImage.
		"""

		# Create figure
		fig, ax = plt.subplots(figsize=(5, 4), dpi=100)
		ax.plot(data)
		ax.set_xlim(0, len(data))
		ax.set_title("Histogram")
		ax.set_xlabel("Intensity")
		ax.set_ylabel("Frequency")

		# Render figure to canvas
		canvas = FigureCanvasAgg(fig)
		canvas.draw()

		# Get RGBA buffer
		buf = canvas.buffer_rgba()
		w, h = fig.canvas.get_width_height()

		# Convert to numpy array
		img = np.asarray(buf)

		# Create QImage
		qimg = QImage(
			img.data,
			w,
			h,
			4 * w,
			QImage.Format.Format_RGBA8888
		).copy()   # copy prevents memory issues

		plt.close(fig)

		return qimg
 
	def QImageToNP(self):
		img = self.image
  
		width = img.width()
		height = img.height()

		ptr = img.bits()
		ptr.setsize(height * width)
		arr = np.frombuffer(ptr, np.uint8).reshape((height, width))
		return arr
  
	def findCorners(self):
		"""Find corners in the image
		"""
		
		if (self.image.isNull()) or (self.image.format() != QImage.Format.Format_Grayscale8):
			print( "findCorners(): self.image is empty or it's NOT a gray scale image." )
			return

		self.prevImage = self.image.copy()
		gray = np.float32(self.QImageToNP())
		dst = cv2.cornerHarris(gray, 2, 3, 0.04)
		dst = cv2.dilate(dst, np.ones((5,5), np.uint8))

		color = cv2.cvtColor(np.uint8(gray), cv2.COLOR_GRAY2BGR)
		color[dst > 0.005 * dst.max()] = [0, 0, 255]

		color = cv2.cvtColor(color, cv2.COLOR_BGR2RGB)
		h, w, ch = color.shape

		qimg = QImage(
			color.data,
			w,
			h,
			ch * w,
			QImage.Format.Format_RGB888
		).copy()

		self.image = qimg

		self.showImageOnScene()
		self.setWindowTitle( f"{self.appFileName}: Corners" )
  		#
  	
		return
		
	def rotateImage(self):
		"""Rotate the image by some degrees, perhaps as given in a dialog box
		"""
		self.prevImage = self.image.copy()

		img = qimage2np(self.image)
		rotated = cv2.rotate(img, cv2.ROTATE_90_CLOCKWISE)
		self.image = np2qimage(rotated)

		self.showImageOnScene()	
		#
  
		return
		
	def findDices(self):
		"""Find dices in active image using ??.
		"""
		print("findDices(..) function is not ready yet.")
		print("Different approaches may be used, here we sketch one alternative that may (or may not) work.")
		#
		# -- your code may be written in between the comment lines below --
		# find dices by looking for large rectangles (squares) in the image matching each color
		# each color can be a small set of color point that can be loaded into custom color list
		# for each color (point set)
		#	find distance to this color (point set) and threshold
		#	perhaps morphological operations on this binary image, erode and dilate
		#	find large area (and check it is almost square)
		#	(to find eyes too, the number of same size black wholes inside the square could be found)
		#	print results, or indicate it on image
		#
		return
		
	def findEyes(self):
		"""Find how many eyes each dice has using ??.
		"""
		print("findEyes(..) function is not ready yet.")
		print("Different approaches may be used, here we sketch one alternative that may (or may not) work.")
		#
		# -- your code may be written in between the comment lines below --
		# Make image into a gray scale image, either by straightforward BGR2GRAY or
		#   by distance to all relevant dice colors, (2-4 sample points for each)
		# Threshold this gray scale image by an appropriate value
		# Find many circles (eyes) of appropriate size in this binary image
		# for each circle
		#	find colors for each circle at 0.8*radius and 1.2*radius, ex. 36 points for [0,10,..,350] degrees
		#	check if the circle is an eye of an dice and the color of the dice
		#	print results (and store it)
		# Finally, print or indicate it on image how many eyes there are for each dice
		#
		return
		
	def findDisk(self):
		"""Find the large disk in the center of the image using ??.
		"""
		print("This function is not ready yet.")
		print("Different approaches may be used, here we sketch one alternative that may (or may not) work.")
		#
		# -- your code may be written in between the comment lines below --
		# find a large circle using HoughCircles
		# perhaps locate center better by locating black center more exact
		# print results, or indicate it on image
		#
		return
		
	def findRedSector(self):
		"""Find red sector for disc in active image using ??.
		"""
		print("This function is not ready yet.")
		print("Different approaches may be used, here we sketch one alternative that may (or may not) work.")
		#
		# -- your code may be written in between the comment lines below --
		# Check color for pixels in a given distance from center [0.75, 0.95]*radius and for all angles [0,1,2, 359]
		# and give 'score' based on how red the pixel is, red > threshold and red > blue and red > green ??
		# (score may be adjusted by position, based on illumination of disk)
		# Find the weighted (based on score) mean position (x,y) for all checked pixels
		# Find, and print perhaps also show on image, the angle of this mean
		return
		
	def findSpeed(self):
		"""Find speed for disk using ??.
		"""
		print("This function is not ready yet.")
		print("Different approaches may be used, here we sketch one alternative that may (or may not) work.")
		#
		# -- your code may be written here --
		#
		return
		
#end class MainWindow

if __name__ == '__main__':
	print( f"{_appFileName}: (version {_version}), using Qt {QT_VERSION_STR}" )
	mainApp = QApplication(sys.argv)
	if (len(sys.argv) >= 2):
		mainWin = MainWindow(fName=sys.argv[1])
	else:
		mainWin = MainWindow()
	mainWin.show()
	if qt6Exist:
		sys.exit(mainApp.exec())
	else:
		sys.exit(mainApp.exec_())
	

# perhaps obsolete documentation:
#  The user manual for IDS camera uEye software development kit (SDK) is helpful
#  for finding and using the IDS interface functions, it used to be available on 
#  https://en.ids-imaging.com/release-note/release-notes-ids-software-suite-4-90.html 
#  It is dated 4/9/2017 and perhaps already obsolete ??. Perhaps rather look in
#  https://en.ids-imaging.com/downloads.html
# 
# Documentation is installed when IDS SW is installed, on my (KS) laptop it is located:
# file:///C:/Program%20Files/IDS/uEye/Help/uEye_Manual/index.html#is_exposuresetexposure.html
#  Also, I have a copy of the SDK user manual September 2008 version on:
#  ...\Dropbox\ELE610\IDS camera\IDS_uEye_SDK_manual_enu*.pdf
#
