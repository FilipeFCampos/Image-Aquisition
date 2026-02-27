#!/usr/bin/env python3
# -*- coding: utf-8 -*-
#
# ../ELE610/py3/appImageViewer2.py    (dice)
#
#  Extends appImageViewer1 by adding some more functionality
#    Color menu can have actions for: dice colors, select colors, ...
#    Circle menu has only one function: HoughCircles
#
# Karl Skretting, UiS, November 2020, June 2022
#   August 2024, make it possible to run with or without cv2 and Qt6 or Qt5
#   November 2025 Use mySystem.py and updated program

# Example on how to use file: 
# (C:\...\Anaconda3) C:\..\py3>activate py12
# (py12) C:\..\py3>python appImageViewer2.py
# (py12) C:\..\py3>python appImageViewer2.py gul4.bmp
# (py12) C:\..\py3>python appImageViewer2.py skive2.bmp

_appFileName = "appImageViewer2"
_author = "Karl Skretting, UiS" 
_version = "2025.11.10"

import sys
import numpy as np

from mySystem import cv2Exist, qt5Exist, qt6Exist

if cv2Exist: 
	import cv2

# Qt 
if qt6Exist:              # https://doc.qt.io/qt-6/classes.html
	from PyQt6.QtCore import Qt, QT_VERSION_STR
	from PyQt6.QtGui import QAction, QColor, QImage
	from PyQt6.QtWidgets import QApplication, QColorDialog, QInputDialog, QMainWindow
	QImage_Format_Grayscale8 = QImage.Format.Format_Grayscale8
elif qt5Exist:            # https://doc.qt.io/qt-5/classes.html
	from PyQt5.QtCore import Qt, QT_VERSION_STR
	from PyQt5.QtGui import QColor, QImage
	from PyQt5.QtWidgets import QAction, QApplication, QColorDialog, QInputDialog, QMainWindow
	QImage_Format_Grayscale8 = QImage.Format_Grayscale8
else:
	print("Importing Qt failed.")
	raise ImportError( f"{_appFileName}: Requires PyQt6 or PyQt5." )
#
# by KS (UiS) 
from appImageViewer1 import MainWindow as inheritedMainWindow 
from funImageTools import np2qimage, qimage2np
from clsHoughCirclesDialog import HoughCirclesDialog

# define 17 colorNames as in: https://doc.qt.io/qt-5/qcolor.html 
colorNames17 = ['white','black','cyan','darkCyan','red','darkRed','magenta','darkMagenta',
				'green','darkGreen','yellow','darkYellow','blue','darkBlue',
				'gray','darkGray','lightGray']

class MainWindow(inheritedMainWindow):  
	"""MainWindow class for this image viewer is inherited from another image viewer.
	"""
	def __init__(self, fName="", parent=None):
		# print( f"File {_appFileName}: (debug) first line in __init__()" )
		super().__init__(fName, parent) # use inherited __init__ with extension as follows
		#
		# set appFileName as it should be, name not inherited from super()...
		self.appFileName = _appFileName 
		if (not self.image.isNull()): 
			self.setWindowTitle( f"{self.appFileName} : {fName}" )
		else:
			self.setWindowTitle(self.appFileName)
		# 
		# print( f"File {_appFileName}: (debug) last line in __init__()" )
		return
	#end function __init__
	
	def initMenu(self):
		"""Initialize Color and Dice menu.
		"""
		super().initMenu()
		a = self.qaSwapRandB = QAction( "Swap red and blue", self)
		a.triggered.connect(self.swapRandB)
		a.setToolTip("Change from RGB to BGR or opposite")
		a = self.qaInvert = QAction( "Invert color in image", self)
		a.triggered.connect(self.invertColor)
		a.setToolTip("Invert black to white, and opposite")
		a = self.qaEditColors = QAction( "Edit custom colors", self)
		a.triggered.connect(self.editColors)
		a.setToolTip("Edit list of custom colors (in QColorDialog)")
		a = self.qaMeanColor = QAction( "Add mean color", self)
		a.triggered.connect(self.meanColorStart)
		a.setToolTip("Add average color from image rectangle to custom color list")
		a = self.qaClearColors = QAction( "Clear custom colors", self)
		a.triggered.connect(self.clearColors)
		a.setToolTip("Clear custom color list, i.e. set all to 'white'")
		a = self.qaSetColors = QAction( "Set custom colors", self)
		a.triggered.connect(self.setColors)
		a.setToolTip("Set custom color list, i.e. set all to standard colors.")
		#
		a = self.qaDistColorRGB = QAction( "Distance to RGB color", self)
		a.triggered.connect(self.distColorRGB)
		a.setToolTip("Make a gray scale image by distance to a selected RGB color")
		a = self.qaBestDistColorRGB = QAction( "Distance to closest RGB color", self)
		a.triggered.connect(self.bestDistColorRGB)
		a.setToolTip("Make a gray scale image by distance to a closest custom RGB color")
		a = self.qaAttractColorRGB = QAction( "Attract to closest RGB color", self)
		a.triggered.connect(self.attractColorRGB)
		a.setToolTip("Attract image to a custom RGB colors")
		#
		a = self.qaFindCircles = QAction( "Find circles", self)
		a.triggered.connect(self.findCircles)
		a.setToolTip("Find circles using cv2.HoughCircles(..)")
		#
		colorMenu = self.mainMenu.addMenu("Color")
		colorMenu.addAction(self.qaSwapRandB)
		colorMenu.addAction(self.qaInvert)
		colorMenu.addSeparator()
		colorMenu.addAction(self.qaClearColors)
		colorMenu.addAction(self.qaSetColors)
		colorMenu.addAction(self.qaEditColors)
		colorMenu.addAction(self.qaMeanColor)
		colorMenu.addSeparator()
		colorMenu.addAction(self.qaDistColorRGB)
		colorMenu.addAction(self.qaBestDistColorRGB)
		colorMenu.addAction(self.qaAttractColorRGB)
		colorMenu.setToolTipsVisible(True)
		# 
		circleMenu = self.mainMenu.addMenu("Circle")
		circleMenu.addAction(self.qaFindCircles)
		circleMenu.setToolTipsVisible(True)
		return
	#end function initMenu3
	
# Some methods that may be used by several of the menu actions
	def setMenuItems(self):
		"""Enable/disable menu items as appropriate.
		"""
		super().setMenuItems()
		isOK = not (self.image.isNull() or self.rubberBandActive)  # what is needed for most actions 
		isGray = (self.image.format() == QImage.Format.Format_Grayscale8) 
		#
		self.qaSwapRandB.setEnabled(isOK and not isGray)   
		self.qaInvert.setEnabled(isOK)   
		self.qaClearColors.setEnabled(True)
		self.qaSetColors.setEnabled(True)
		self.qaEditColors.setEnabled(True)
		self.qaMeanColor.setEnabled(isOK)
		self.qaDistColorRGB.setEnabled(isOK and not isGray)
		self.qaBestDistColorRGB.setEnabled(isOK and not isGray)
		self.qaAttractColorRGB.setEnabled(isOK and not isGray)
		#
		self.qaFindCircles.setEnabled(isOK and isGray)  
		return
		
# Methods for actions on the Color-menu
	def swapRandB(self):
		"""Swap red and blue component of RGB or BGR image 
		Have no 'undo' here as doing the operation once more undo these changes, 
		thus 'undo' will undo previous operation as before.
		"""
		if (not self.image.isNull()):
			A = qimage2np(self.image)
			if (A.ndim == 3) and (A.shape[2] >= 3):
				print( "swapRandB(): swap red and blue component of RGB or BGR image" )
				self.image = np2qimage(A[:,:,[2,1,0]])
				self.showImageOnScene()
				self.setWindowTitle( f"{self.appFileName} : image where Red and Blue components are swapped" )
			#
			self.setMenuItems()
		return
		
	def invertColor(self):
		"""Invert black to white and white to black.
		Have no 'undo' here as doing the operation once more undo these changes, 
		thus 'undo' will undo previous operation as before.
		"""
		if (not self.image.isNull()):
			A = qimage2np(self.image)
			if (A.dtype == np.uint8):
				print( "invertColor(): invert black to white and white to black" )
				A = (255-A).astype(np.uint8)
				self.image = np2qimage(A)
				self.showImageOnScene()
				self.setWindowTitle( f"{self.appFileName} : image where black and white are swapped" )
			#
			self.setMenuItems()
		return
		
	def editColors(self):
		"""Set colors for the custom color list in QColorDialog by simply calling it.
		"""
		newColor = QColorDialog.getColor(title="You may now add or change custom colors.")
		if newColor.isValid():
			print( f"selctColor(): selected color from dialog box is {newColor.name()}." )
			print( f"  There are {QColorDialog.customCount()} colors in the custom color list:" )
			for cNo in range(QColorDialog.customCount()):
				print( f"  {QColorDialog.customColor(cNo).name()}", end="" )
			print(" ")
		else:
			print( "selctColor(): no valid color, [Cancel] button pressed." )
		#
		return
	
	def meanColorStart(self):
		"""Turn rubber band on to select rectangle for color
		"""
		if (not self.image.isNull()):
			self.rubberBandActive = True
			self.view.rubberBandRectGiven.connect(self.meanColorEnd)
			self.status.setText("Use mouse click-and-drag to select color rectangle")
			self.setMenuItems()
		return
	
	def meanColorEnd(self, rectangle):
		"""Find mean color using the input rectangle (in image pixels) on the current pixmap .
		The mean color replaces the first 'white' color in QColorDialog custom color list.
		This function does not change the image.
		"""
		def intRGB(rgb):
			# (r,g,b) = intRGB(rgb)
			r = min(max(0,int(rgb[0]+0.5)),255)
			g = min(max(0,int(rgb[1]+0.5)),255)
			b = min(max(0,int(rgb[2]+0.5)),255)
			return (r,g,b)
		#
		if self.rubberBandActive:  
			self.rubberBandActive = False
			self.view.rubberBandRectGiven.disconnect(self.meanColorEnd)
			x1 = max(0, rectangle.topLeft().x())
			x2 = min(rectangle.bottomRight().x(), self.image.width())
			y1 = max(0, rectangle.topLeft().y())
			y2 = min(rectangle.bottomRight().y(), self.image.height())
			w = x2 - x1
			h = y2 - y1
			#
			A = qimage2np(self.image)   # prefer a numpy array for the image
			R = np.float32(np.reshape(A[y1:y2,x1:x2,:], (w*h, 3)))
			print(f"  A is ndarray of {A.dtype.name}, shape: {str(A.shape)}")
			print(f"  (x1,y1) = ({x1},{y1}),  (x2,y2) = ({x2},{y2}),  (w,h) = ({w},{h})  w*h = {w*h}")
			print(f"  R is ndarray of {R.dtype.name}, shape: {str(R.shape)}")
			#
			meanCol = np.mean(R, axis=0)  # ndarray 
			print(f"  mean color in rectangle is = ({meanCol[2]:5.1f}, {meanCol[1]:5.1f}, {meanCol[0]:5.1f}) (rgb)")
			b = min(max(0,int(meanCol[0]+0.5)),255)
			g = min(max(0,int(meanCol[1]+0.5)),255)
			r = min(max(0,int(meanCol[2]+0.5)),255)
			print(f"  mean color in rectangle is = ({r:3d},   {g:3d},   {b:3d}  ) (rgb)")
			#
			for cNo in range(QColorDialog.customCount()):
				if QColorDialog.customColor(cNo) == QColor('white'):
					QColorDialog.setCustomColor(cNo, QColor(r,g,b))
					break
			#
			self.setMenuItems()  # meanColor should be turned back on
			#
		return
	
	def clearColors(self):
		"""Clear all custom colors, i.e. set each to 'white'
		"""
		for cNo in range(QColorDialog.customCount()):
			if not (QColorDialog.customColor(cNo) == QColor('white')):
				QColorDialog.setCustomColor(cNo, QColor('white'))
		return
		
	def setColors(self):
		"""Set all custom colors, i.e. set each to standard color
		"""
		for cNo in range(min(QColorDialog.customCount(),16)):
			QColorDialog.setCustomColor(cNo, QColor(colorNames17[cNo+1]))
		return
		
	def distColorRGB(self):
		"""Make binary image by testing if pixel color is close to a selected RGB color.
		Distance is measured for each pixel p with color (r,g,b) to selected color (R,G,B) as
		   d = max(abs(r-R), abs(g-G), abs(b-B)), 
		where d is pixel value for resulting gray scale image
		"""
		color = QColorDialog.getColor(title="Select the color to measure distance to.")
		if color.isValid():
			print(f"  selected color is {color.name()}")
			bgr = [color.blue(), color.green(), color.red()]
			A = qimage2np(self.image).astype(np.float32)   # prefer a numpy array for the image
			if (A.ndim > 2) and (A.shape[2] >= 3): 
				A = A[:,:,:3]  
				B = np.ones(shape=A.shape, dtype=np.float32)  # the one color image
				B[:,:,:] = bgr
				D = np.max(np.abs(A-B),axis=2).astype(np.uint8)  # the distance image
				del B
			else:
				grayLevel = int((color.red() + color.green() + color.blue() + 0.5)/3)
				print(f"Color '{color.name()}' = ({color.red()}, {color.green()}, {color.blue()}) has grayLevel {grayLevel}")
				D = np.abs(A - grayLevel).astype(np.uint8)
				del grayLevel
			#
			print(f"  A is ndarray of {A.dtype.name}, shape: {str(A.shape)}")
			print(f"  D is ndarray of {D.dtype.name}, shape: {str(D.shape)}, max: {D.max()}")
			#
			self.prevImage = self.image   
			self.image = np2qimage(D)
			self.showImageOnScene()
			self.setWindowTitle( f"{self.appFileName}: distColorRGB(): distance to color {color.name()}" )
			self.status.setText(f"Distance image, (w,h) = ({self.image.width()},{self.image.height()})")
			self.setMenuItems() 
			#
		return
		
	def bestDistColorRGB(self):
		"""Make binary image by testing if pixel color is close to one of custom RGB color.
		Distance is measured for each pixel p with color (r,g,b) to custom colors (Ri,Gi,Bi) as
		   d = min_i max(abs(r-Ri), abs(g-Gi), abs(b-Bi)),   i in range(nofCustomColors)
		where d is pixel value for resulting gray scale image
		"""
		if (not self.image.isNull()):
			A = qimage2np(self.image).astype(np.float32)   # prefer a numpy array for the image
			if (A.ndim > 2) and (A.shape[2] >= 3): 
				A = A[:,:,:3] 
			D = 255*np.ones((A.shape[0], A.shape[1]), dtype=np.uint8)
			for cNo in range(QColorDialog.customCount()):
				color = QColorDialog.customColor(cNo)
				if not (color == QColor('white')):
					if (len(A.shape) > 2) and (A.shape[2] >= 3): 
						bgr = [color.blue(), color.green(), color.red()]
						B = np.ones(shape=A.shape, dtype=np.float32)  # the one color image
						B[:,:,:] = bgr
						Di = np.max(np.abs(A-B),axis=2).astype(np.uint8)  # the distance image
						del B
					else:
						grayLevel = int((color.red() + color.green() + color.blue() + 0.5)/3)
						Di = np.abs(A - grayLevel).astype(np.uint8)
					#end if
					D = np.minimum(D,Di)
				#end if
			#end for
			print(f"  A is ndarray of {A.dtype.name}, shape: {str(A.shape)}")
			print(f"  D is ndarray of {D.dtype.name}, shape: {str(D.shape)}, max: {D.max()}")
			#
			self.prevImage = self.image   
			self.image = np2qimage(D)
			self.showImageOnScene()
			self.setWindowTitle( f"{self.appFileName}: bestDistColorRGB(): distance to best color" )
			self.status.setText(f"Distance image, (w,h) = ({self.image.width()},{self.image.height()})")
			self.setMenuItems() 
		return
		
	def attractColorRGB(self):
		"""Make image by assigning colors to closest of custom RGB colors.
		"""
		if (not self.image.isNull()):
			A = qimage2np(self.image).astype(np.float32)   # prefer a numpy array for the image
			if (A.ndim > 2) and (A.shape[2] >= 3): 
				A = A[:,:,:3] 
			D = 255*np.ones((A.shape[0], A.shape[1], QColorDialog.customCount()), dtype=np.uint8)   # 3D-array
			for cNo in range(QColorDialog.customCount()):
				color = QColorDialog.customColor(cNo)
				if not (color == QColor('white')):
					if (A.ndim > 2) and (A.shape[2] >= 3): 
						bgr = [color.blue(), color.green(), color.red()]
						B = np.ones(shape=A.shape, dtype=np.float32)  # the one color image
						B[:,:,:] = bgr
						D[:,:,cNo] = np.max(np.abs(A-B),axis=2).astype(np.uint8)  # the distance images
						del B
					else:
						grayLevel = int((color.red() + color.green() + color.blue() + 0.5)/3)
						D[:,:,cNo] = np.abs(A - grayLevel).astype(np.uint8)
					#end if
				#end if
			#end for
			print(f"  A is ndarray of {A.dtype.name}, shape: {str(A.shape)}")
			print(f"  D is ndarray of {D.dtype.name}, shape: {str(D.shape)}, max: {D.max()}")
			(distLimit,ok) = QInputDialog.getInt(self,    # parent
					f"attractColorRGB(): input 'distLimit'",  # title
					"Give limit distance for attracted color (else 'white')",      # label
					value=25, min=0, max=255)
			print(f"QInputDialog.getInt(..) returned  distLimit = {distLimit},  ok = {ok}")
			if ok:
				B = 255*np.ones((A.shape[0], A.shape[1], 3), dtype=np.uint8)
				minD = D.min(axis=2)  # distance to closest color
				I = D.argmin(axis=2)  # indexes for best color
				for cNo in range(QColorDialog.customCount()):
					color = QColorDialog.customColor(cNo)
					if not (color == QColor('white')):
						idx = np.logical_and(I==cNo, minD<=distLimit)
						print(f"  set {np.count_nonzero(idx)} pixels to color {color.name()}")
						B[idx,0] = color.blue()   # numpy array is BGR!
						B[idx,1] = color.green()
						B[idx,2] = color.red()
					#end if
				#end for
				print(f"  B is ndarray of {B.dtype.name}, shape: {str(B.shape)}")
				#
				self.prevImage = self.image   
				self.image = np2qimage(B)
				self.showImageOnScene()
				self.setWindowTitle( f"{self.appFileName}: bestDistColorRGB(): distance to best color" )
				self.status.setText(f"Distance image, (w,h) = ({self.image.width()},{self.image.height()})")
				self.setMenuItems() 
			#end ok
		return
		
	# Methods for actions on the Dice-menu
	def tryHoughCircles(self, t):
		"""Simply display results for the parameters given in tuple 't', without committing.
		"""
		if not self.image.isNull():
			B = qimage2np(self.image)    # a 2D black-white image should be used as input
			(dp, minDist, param1, param2, minRadius, maxRadius, maxCircles) = t
			print("tryHoughCircles(): now called using:")
			print(f"t = (dp={dp}, minDist={minDist}, param1={param1}, param2={param2}, minRadius={minRadius}, maxRadius={maxRadius})")
			circFound = cv2.HoughCircles(B, cv2.HOUGH_GRADIENT, dp=dp, minDist=minDist,
					param1=param1, param2=param2, minRadius=minRadius, maxRadius=maxRadius)
			#
			if isinstance(circFound, np.ndarray):
				print(f"circFound is a numpy array of ndim={circFound.ndim}, shape={circFound.shape} and dtype={circFound.dtype}")
				circFound = np.int16(np.around(circFound))
				print(f"  Found {circFound.shape[1]} circles with radius from {circFound[0,:,2].min()} to {circFound[0,:,2].max()}")
				imgBGR = cv2.cvtColor(B, cv2.COLOR_GRAY2BGR)  # and result shown in a BGR image
				for i in range(min(maxCircles, circFound.shape[1])):
					(x,y,r) = ( circFound[0,i,0], circFound[0,i,1], circFound[0,i,2] )  # center and radius
					cv2.circle(imgBGR, (x,y), r, (255, 0, 255), 2) # and circle outline 
					print(f"  circle {i} has center in ({x},{y}) and radius {r}")
				#end for
				print(f"  imgBGR is ndarray of {imgBGR.dtype.name}, shape: {str(imgBGR.shape)}")
				self.showImageOnScene( np2qimage(imgBGR) )   
			else:
				self.showImageOnScene()   # original
		return
	
	def findCircles(self):
		"""Find circles in active image using HoughCircles(..)
		"""
		if cv2Exist and (self.image.format() == QImage_Format_Grayscale8):
			# check if image is binary as it should be, i.e. values should be 0 or 255
			B = qimage2np(self.image) 
			count0 = (B==0).sum()
			count255 = (B==255).sum()
			if (count0+count255)==B.size:
				print("findHoughLines(): image B is binary as it should be, ", end="")
			else: 
				print("findHoughLines(): image B is grayscale but not binary, ", end="") 
			print(f"{count0} 0-values, {count255} 255-values, and {B.size=}") 
			#
			if ((count0+count255)==B.size):
				d = HoughCirclesDialog(self, title="Select parameters that locate the dice eyes") 
				(dp, minDist, param1, param2, minRadius, maxRadius, maxCircles) = d.getValues()   # display dialog and return values
				if d.result():   # 1 if accepted (OK), 0 if rejected (Cancel)
					self.prevImage = self.image
					circFound = cv2.HoughCircles(B, cv2.HOUGH_GRADIENT, dp=dp, minDist=minDist,
							param1=param1, param2=param2, minRadius=minRadius, maxRadius=maxRadius)
					if isinstance(circFound, np.ndarray):
						print(f"circFound is a numpy array of ndim={circFound.ndim}, shape={circFound.shape} and dtype={circFound.dtype}")
						circFound = np.int16(np.around(circFound))
						print(f"  Found {circFound.shape[1]} circles with radius from {circFound[0,:,2].min()} to {circFound[0,:,2].max()}")
						imgBGR = cv2.cvtColor(B, cv2.COLOR_GRAY2BGR)  # and result shown in a BGR image
						for i in range(min(maxCircles, circFound.shape[1])):
							(x,y,r) = ( circFound[0,i,0], circFound[0,i,1], circFound[0,i,2] )  # center and radius
							cv2.circle(imgBGR, (x,y), r, (255, 0, 255), 2) # and circle outline 
							print(f"  circle {i} has center in ({x},{y}) and radius {r}")
						#end for
						self.image = np2qimage(imgBGR) 
						self.setWindowTitle( f"{self.appFileName}: findCircles " + \
								f"shows {min(maxCircles, circFound.shape[1])} circles, " + \
								f"found {circFound.shape[1]} circles." )
						self.status.setText(f"Image with circles, (w,h) = ({self.image.width()},{self.image.height()})")
					else:
						self.setWindowTitle( f"{self.appFileName} : Unexpected result from HoughCircles." )
					#
				# it is important to do the two lines below also if Cancel was pressed in dialog
				self.showImageOnScene()
				self.setMenuItems()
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
	
