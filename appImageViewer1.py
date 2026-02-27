#!/usr/bin/env python3
# -*- coding: utf-8 -*-
#
# ../ELE610/py3/appImageViewer1.py 
#
#  includes classes: MyGraphicsView, MainWindow
#
#  A simple program to show an image, it has some more options than appImageViewer
#    File menu: Open File, Save File, Clear Image, Print Info, and (Close and) Quit
#    Scale menu: Scale 1, Scale Up, and Scale down
#    Edit menu: Crop, to Gray, to Edges, Filter image, to Binary, find Lines and undo Last
#  In the bottom it shows the value for the pixel that mouse points on (without clicking)
#
# Karl Skretting, UiS, September-October 2018, February 2019
#   September-November 2021, June 2022
#   January-February 2024 (add HoughLines option)
#   August 2024, make it possible to run with or without cv2 and Qt6 or Qt5
#   October 2025 Use mySystem.py, the image in MainWindow is now stored only as a QImage object
#      and converted to QPixmap or numpy array only when needed. I have also tried to
#      clean up code a little bit, especially when it comes to image convertion and for rubber band.

# Example on how to use file:
# (C:\...\Anaconda3) C:\..\py3>activate py12
# (py12) C:\..\py3>python appImageViewer1.py
# (py12) C:\..\py3>python appImageViewer1.py rutergray.png
# (py12) C:\..\py3>python appImageViewer1.py toTerninger.bmp

_appFileName = "appImageViewer1"
_author = "Karl Skretting, UiS" 
_version = "2026.01.06" 

import sys
# from pathlib import Path  # https://docs.python.org/3/library/pathlib.html 
import numpy as np 
# 
# Qt 
from mySystem import cv2Exist, qt5Exist, qt6Exist, imagePath, findMyImageFile
if qt6Exist:              # https://doc.qt.io/qt-6/classes.html
	from PyQt6.QtCore import Qt, QPoint, QRect, QSize, QT_VERSION_STR, pyqtSignal
	from PyQt6.QtGui import QAction, QImage, QPixmap, QTransform
	from PyQt6.QtWidgets import (QApplication, QMainWindow, QFileDialog, QLabel, 
			QGraphicsView, QGraphicsScene, QGraphicsPixmapItem, QRubberBand)
	QFileDialog_DontUseNativeDialog = QFileDialog.Option.DontUseNativeDialog  
	QFileDialog_HideNameFilterDetails = QFileDialog.Option.HideNameFilterDetails
	Qt_IgnoreAspectRatio = Qt.AspectRatioMode.IgnoreAspectRatio
	Qt_FastTransformation = Qt.TransformationMode.FastTransformation
	Qt_LeftButton = Qt.MouseButton.LeftButton
	Qt_RightButton = Qt.MouseButton.RightButton
	QImage_Format_Indexed8 = QImage.Format.Format_Indexed8
	QImage_Format_Grayscale8 = QImage.Format.Format_Grayscale8
	QImage_Format_RGB32 = QImage.Format.Format_RGB32
	QRubberBand_Rectangle = QRubberBand.Shape.Rectangle
elif qt5Exist:            # https://doc.qt.io/qt-5/classes.html
	from PyQt5.QtCore import Qt, QPoint, QRect, QSize, QT_VERSION_STR, pyqtSignal
	from PyQt5.QtGui import QImage, QPixmap, QTransform
	from PyQt5.QtWidgets import (QApplication, QMainWindow, QAction, QFileDialog, QLabel, 
			QGraphicsView, QGraphicsScene, QGraphicsPixmapItem, QRubberBand)
	QFileDialog_DontUseNativeDialog = QFileDialog.DontUseNativeDialog  
	QFileDialog_HideNameFilterDetails = QFileDialog.HideNameFilterDetails
	Qt_IgnoreAspectRatio = Qt.IgnoreAspectRatio
	Qt_FastTransformation = Qt.FastTransformation
	Qt_LeftButton = Qt.LeftButton
	Qt_RightButton = Qt.RightButton
	QImage_Format_Indexed8 = QImage.Format_Indexed8
	QImage_Format_Grayscale8 = QImage.Format_Grayscale8
	QImage_Format_RGB32 = QImage.Format_RGB32
	QRubberBand_Rectangle = QRubberBand.Rectangle
else:
	print("Importing Qt failed.")
	raise ImportError( f"{_appFileName}: Requires PyQt6 or PyQt5." )
#
# by KS (UiS) 
from clsResizeDialog import ResizeDialog
from funImageTools import np2qimage, qimage2np, smoothFilter 
if cv2Exist:
	import cv2
	from clsEdgeDialog import EdgeDialog
	from clsFilterDialog import FilterDialog
	from clsThresholdDialog import ThresholdDialog   # toBinary
	from clsHoughLinesDialog import HoughLinesDialog, getBestHoughLines, draw_lines
#

class MyGraphicsView(QGraphicsView):
	"""This is the viewer where the image is shown, it is a simple extension of QGraphicsView.
	
	Mouse events, and rubber band, are processed in this class.
	Note that this class uses some variables belonging to the parent,
	  self.parent().rubberBandActive  is used to start rubber band when left button is pressed
	  self.parent().image       is used to find image size, pixel values and image format
	  self.parent().pixelInfo   where the pixel information is shown
	"""
	rubberBandRectGiven = pyqtSignal(QRect) 

	def __init__(self, scene, parent=None):
		"""Initialize, basically as for the inherited class QGraphicView.
		Add mouse tracking and rubber band functionality.
		"""
		super().__init__(scene, parent)
		#
		self.setMouseTracking(True)
		self.pos1 = QPoint()
		self.rubberBand = QRubberBand(QRubberBand.Shape.Rectangle, self)
		self.rubberBand.hide()   
		return	# __init__(self)
		
	def mousePressEvent(self, event):
		"""Print where the mouse is when a mouse button is pressed.
		Note that event.pos() gives the location in the view, while (x,y) gives the
		location in the scene, which here corresponds to the pixel index.
		"""
		p = self.parent()
		posScene = self.mapToScene(event.pos())
		(x,y) = (int(posScene.x()), int(posScene.y()))
		#
		if (event.button() == Qt_LeftButton):
			print( "MyGraphicsView.mousePressEvent: Press LeftButton at:  ", end='') 
			self.pos1 = event.pos()
			if p.rubberBandActive:
				self.rubberBand.setGeometry(QRect(event.pos(), QSize()))
				self.rubberBand.show()
		if (event.button() == Qt_RightButton):
			# no functionality added for right button
			print( "MyGraphicsView.mousePressEvent: Press RightButton at: ", end='')
		#
		print( f"{str(event.pos())}, in scene at (x,y) = ({x},{y})" )
		return 
		
	def mouseMoveEvent(self, event): 
		"""Displays position of mouse pointer and, from the QImage object, the pixel color. 
		If not self.rubberBand.isHidden(), also updates the rubber band rectangle.
		"""
		p = self.parent()
		(w,h) = (p.image.width(), p.image.height())
		if not self.rubberBand.isHidden():   # or  self.rubberBand.isVisible()  ??
			self.rubberBand.setGeometry(QRect(self.pos1, event.pos()).normalized()) 
		# 
		posScene = self.mapToScene(event.pos())
		(x,y) = (int(posScene.x()), int(posScene.y()))
		if ((x >= 0) and (x < w) and (y >= 0) and (y < h)):
			if not p.image.isNull():  
				col = p.image.pixelColor(x, y)
				if (p.image.format() == QImage_Format_Indexed8): 
					(r,g,b,a) = (col.red(), col.green(), col.blue(), col.alpha())
					index = p.image.pixelIndex(x, y)
					p.pixelInfo.setText( f"(x,y) = ({x},{y}):  {index = },   (r,g,b,a) = ({r},{g},{b},{a})" )
				elif (p.image.format() == QImage_Format_RGB32): 
					(r,g,b) = (col.red(), col.green(), col.blue())
					p.pixelInfo.setText( f"(x,y) = ({x},{y}):  RGB32: (r,g,b) = ({r},{g},{b})" )
				elif (p.image.format() == QImage_Format_Grayscale8): 
					p.pixelInfo.setText( f"(x,y) = ({x},{y}):  gray  = {col.value()}" )
				else: 
					(r,g,b,a) = (col.red(), col.green(), col.blue(), col.alpha())
					p.pixelInfo.setText( f"(x,y) = ({x},{y}):  (r,g,b,a) = ({r},{g},{b},{a})" )
			else: 
				p.pixelInfo.setText( f"(x,y) = ({x},{y})" )
		else:
			p.pixelInfo.setText(f"In scene: (x,y) = ({x},{y})") 
		return

	def mouseReleaseEvent(self, event):
		"""Just print when a mouse button is released.
		If not self.rubberBand.isHidden() a signal with the rubber band rectangle is emitted
		"""
		if (event.button() == Qt_LeftButton):
			print("MyGraphicsView.mouseReleaseEvent():  Left mouse button released")
			if not self.rubberBand.isHidden():   # or  self.rubberBand.isVisible()  ??
				self.rubberBand.hide()
				posScene = self.mapToScene(self.pos1)
				(x,y) = (int(posScene.x()), int(posScene.y()))
				posScene = self.mapToScene(event.pos())
				(w,h) = (int(posScene.x())-x, int(posScene.y())-y)
				self.rubberBandRectGiven.emit( QRect(x,y,w,h).normalized() )
			#
		elif (event.button() == Qt_RightButton):
			print("MyGraphicsView.mouseReleaseEvent():  Right mouse button released.")
		#end if
		return
	#end class MyGraphicsView
	
	
class MainWindow(QMainWindow):  
	"""MainWindow class for this simple image viewer."""
	
	# initialization methods used when an object is created
	def __init__(self, fName="", parent=None):
		"""Initialize the main window object with title, location and size,
		an empty image, scene and view, labels for status and position information.
		A file name 'fName' may be given as input (from command line when program is started)
		and if so the file (an image) will be opened and displayed.
		"""
		# print( "File {_appFileName}: (debug) first line in MainWindow.__init__()" )
		super().__init__(parent) 
		self.scaleUpFactor = 1.4142135623730951   # 2 or np.sqrt(2.0)
		self.appFileName = _appFileName    # may be overwritten, ex: appImageViewer2
		self.rubberBandActive = False
		
		self.image = QImage()        # a null image
		self.prevImage = QImage()    # another (for previous image)
		self.scene = QGraphicsScene(parent=self)
		self.view = MyGraphicsView(self.scene, parent=self) 
		#
		# layout, resizeEvent place the view and the labels at the bottom
		self.status = QLabel('Open image to display it.', parent = self)
		self.pixelInfo = QLabel(' ', parent = self)
		self.initMenu()  # menu is needed before (!) self.openImageFile(..)
		self.setGeometry(150, 50, 1400, 800)  # initial window position and size
		#
		if isinstance(fName, str) and (fName != ""):
			self.openImageFile(fName)
		#
		if (not self.image.isNull()): 
			self.setWindowTitle( f"{self.appFileName} : {fName}" )
		else:
			self.setWindowTitle(self.appFileName)
		#
		self.setMenuItems()
		# print( f"File {_appFileName}:  (debug) last line in MainWindow.__init__()" )
		return
	#end function __init__  
	
	def resizeEvent(self, arg1):
		"""Make the size of the view follow any changes in the size of the main window.
		This method is a 'slot' that is called whenever the size of the main window changes.
		"""
		self.view.setGeometry( 0, 25, self.width(), self.height()-60 ) 
		self.status.setGeometry(5, self.height()-32, (self.width()//2)-10, 30) 
		self.pixelInfo.setGeometry((self.width()//2)+5, self.height()-32, (self.width()//2)-10, 30) 
		return
	
	def mousePressEvent(self, event):
		"""Just print which mouse button has been pressed in the main window.
		Note that the view catches most mouse events, so this does only happen
		when mouse is on the bottom of the main window; the status line.
		Normally we are fine if this function does nothing (is not included here).
		"""
		if (event.button() == Qt_LeftButton):
			print("MainWindow: Press LeftButton at:  " + str(event.pos()))
		if (event.button() == Qt_RightButton):
			print("MainWindow: Press RightButton at: " + str(event.pos()))
		return
	
	def initMenu(self):
		"""Initialize File, Scale, and Edit menus."""
		# print( f"File {_appFileName}:  (debug) first line in MainWindow.initMenu()" )
		#
		a = self.qaOpenFile = QAction('Open file', self)
		a.setShortcut('Ctrl+O')
		a.triggered.connect(self.openImageFile) 
		a = self.qaSaveFile = QAction('Save file', self)
		a.setShortcut('Ctrl+S')
		a.triggered.connect(self.saveImageFile)
		a = self.qaClearImage = QAction('Clear image', self)
		a.setShortcut('Ctrl+C')
		a.setToolTip('Remove the current image item from scene.')
		a.triggered.connect(self.clearImage) 
		a = qaPrintInfo = QAction('Print info', self)
		a.setShortcut('Ctrl+P')
		a.triggered.connect(self.printInfo)
		a = qaQuitProgram = QAction('Quit', self)
		a.setShortcut('Ctrl+Q')
		a.setToolTip('Close and quit program')
		a.triggered.connect(self.quitApp)
		#
		a = self.qaScaleOne = QAction('scale 1', self)
		a.setShortcut('Ctrl+1')
		a.triggered.connect(self.scaleOne)
		a = self.qaScaleUp = QAction('scale Up', self)
		a.setShortcut('Ctrl++')
		a.triggered.connect(self.scaleUp)
		a = self.qaScaleDown = QAction('scale Down', self)
		a.setShortcut('Ctrl+-')
		a.triggered.connect(self.scaleDown)
		#
		a = self.qaCrop = QAction('Crop image', self)
		a.triggered.connect(self.cropStart)
		a.setToolTip('Crop the current image, start by indicating rectangle to keep')
		a = self.qaResize = QAction('Resize image', self)
		a.triggered.connect(self.resizeImage) 
		a.setToolTip('Resize the current image') 
		a.setShortcut('Ctrl+R')  # as in IrfanView
		a = self.qaToGray = QAction('to Gray', self)
		a.triggered.connect(self.toGray)
		a.setToolTip('Convert the current (numpy) BGR image to gray scale, and show it')
		a.setShortcut('Ctrl+G')
		a = self.qaToEdges = QAction('to Edges', self)
		a.triggered.connect(self.toEdges)
		a.setToolTip('Use Sobel filters and low-pass filter and find edges.')
		a.setShortcut('Ctrl+E')
		a = self.qaFilter = QAction('Filter image', self)
		a.triggered.connect(self.filterImage)
		a.setToolTip('Define a filter plus a low-pass filter and filter image.')
		a = self.qaToBinary = QAction('to Binary', self)
		a.triggered.connect(self.toBinary)
		a.setToolTip('Threshold image to make binary image.')
		a.setShortcut('Ctrl+B')
		a = self.qaFindLines = QAction('find Lines', self)
		a.triggered.connect(self.findHoughLines)
		a.setToolTip('Find lines using HoughLines or HoughLinesP.')
		a.setShortcut('Ctrl+L')
		a = self.qaUndoLast = QAction('Undo last', self)
		a.setShortcut('Ctrl+Z')
		a.triggered.connect(self.undoLast)
		#
		# menuBar is a function in QMainWindow class, returns a QMenuBar object
		self.mainMenu = self.menuBar()  
		self.fileMenu = self.mainMenu.addMenu('&File')
		self.fileMenu.addAction(self.qaOpenFile)
		self.fileMenu.addAction(self.qaSaveFile)
		self.fileMenu.addAction(self.qaClearImage)
		self.fileMenu.addAction(qaPrintInfo)
		self.fileMenu.addAction(qaQuitProgram)
		self.fileMenu.setToolTipsVisible(True)
		#
		scaleMenu = self.mainMenu.addMenu('&Scale')
		scaleMenu.addAction(self.qaScaleOne)
		scaleMenu.addAction(self.qaScaleUp)
		scaleMenu.addAction(self.qaScaleDown)
		#
		editMenu = self.mainMenu.addMenu('&Edit')
		editMenu.addAction(self.qaCrop)
		editMenu.addAction(self.qaResize)
		editMenu.addAction(self.qaToGray)
		editMenu.addAction(self.qaToEdges)
		editMenu.addAction(self.qaFilter)
		editMenu.addAction(self.qaToBinary)
		editMenu.addAction(self.qaFindLines)
		editMenu.addAction(self.qaUndoLast)
		editMenu.setToolTipsVisible(True)
		# print( f"File {_appFileName}: (debug) last line in MainWindow.initMenu()" )
		return
	
	def setMenuItems(self):
		"""Enable/disable actions, i.e. menu items, as appropriate.
		"""
		isOK = not (self.image.isNull() or self.rubberBandActive)  # what is needed for most actions 
		isGray = (self.image.format() == QImage.Format.Format_Grayscale8) 
		# print(f"setMenuItems(): {isOK=}, {isGray=}, {self.rubberBandActive=}, {cv2Exist=}")
		self.qaSaveFile.setEnabled(not self.rubberBandActive)
		self.qaClearImage.setEnabled(isOK)
		self.qaScaleOne.setEnabled(isOK)
		self.qaScaleUp.setEnabled(isOK)
		self.qaScaleDown.setEnabled(isOK) 
		#
		self.qaCrop.setEnabled(isOK)
		self.qaResize.setEnabled(isOK)
		self.qaToGray.setEnabled(isOK and (not isGray))
		self.qaToEdges.setEnabled(cv2Exist and isOK and isGray)
		self.qaFilter.setEnabled(cv2Exist and isOK and isGray)
		self.qaToBinary.setEnabled(cv2Exist and isOK and isGray)
		self.qaFindLines.setEnabled(cv2Exist and isOK and isGray)
		self.qaUndoLast.setEnabled(not self.prevImage.isNull())
		return
	
	# some common functions used in several actions
	def showImageOnScene(self, qim=None):  
		"""Copy qim, or self.image, to a pixmap object and show it on scene
		"""
		if qim == None: qim = self.image
		if (not qim.isNull()):
			# clear the scene
			for item in self.scene.items():      # remove all items in scene
				if item.parentItem() is None:    # skip child items
					self.scene.removeItem(item)  # as this also removes child items
			#
			pixmap = QPixmap.fromImage(qim)
			self.scene.addPixmap(pixmap)    
			self.scene.setSceneRect(0, 0, pixmap.width(), pixmap.height())
			self.scaleOne() 
		#
		return 
	
	# Methods for open, save and close image file
	def openImageFile(self, fName=""):   
		"""Open an image file as QImage object and if ok update self.image and show image.
		Look for the file in fName in current directory, in home directory
		and also in my image directory and its sub-directories
		"""
		print(f"openImageFile() started, {fName=}" )   # starts with fName=False ???
		# we suppose format is given by 4 last chars of fName.lower()
		# as given: https://doc.qt.io/qt-6/qpixmap.html#reading-and-writing-image-files 
		qtReadFormats = ['.bmp', '.cur', '.gif', '.ico', 'jfif', 'jpeg', '.jpg', \
		                 '.pbm', '.pgm', '.png', '.ppm', '.svg', 'svgz', '.xbm', '.xpm']
		#
		if (not isinstance(fName,str)) or (fName == ""):
			fName, used_filter = QFileDialog.getOpenFileName(
					parent=self, 
					caption="Open image file", 
					directory=str(imagePath), 
					filter="JPG files (*.jpg);;BMP files (*.bmp);;PNG files (*.png);;All files (*)", 
					options=QFileDialog_DontUseNativeDialog  # | QFileDialog_HideNameFilterDetails
			)
		# 
		fPath = findMyImageFile(fName)   
		#
		if fPath.is_file():
			fName = str(fPath)
			if fName[-4:].lower() in qtReadFormats: 
				if self.image.load(fName): 
					print(f"Image {fName} is loaded from disk")
					self.showImageOnScene()  
					self.setWindowTitle( f"{self.appFileName} : {fName}")
					self.status.setText(f"Image, (w,h) = ({self.image.width()},{self.image.height()})")
				else:
					print(f"Image {fName} was not loaded from disk" )
					self.setWindowTitle( f"openImageFile: error for file {fName}")  
				#
				self.setMenuItems() 
			else: 
				print(f"File {fName} is probably not an image file that can be loaded in Qt")
		else:
			print(f"File {fName} does not exist (can not be found)")
		# 
		return
	
	def saveImageFile(self):
		"""Use the Qt QFileDialog.getSaveFileName to select file to save image into.
		Then save the QImage object in self.image into this file.
		"""
		fName, used_filter = QFileDialog.getSaveFileName(
				parent=self, 
				caption="Save image file as", 
				directory=str(imagePath), 
				filter="JPG files (*.jpg);;BMP files (*.bmp);;PNG files (*.png);;All files (*)", 
				options=QFileDialog_DontUseNativeDialog  # | QFileDialog_HideNameFilterDetails
		)
		if (fName != ""): 
			if self.image.save(fName):
				print(f"Saved image into file {fName}")
				self.setWindowTitle(f"{self.appFileName} : {fName} is saved")
				self.status.setText(f"Image, (w,h) = ({self.image.width()},{self.image.height()})")
			else:
				print("Failed to save image into file {fName}")
			#end if
		#end if  
		return
		
	def clearImage(self):
		"""Move the current image to prevImage and clear scene, view and image
		"""
		if not self.image.isNull(): 
			self.prevImage = self.image
			self.image = QImage()    # a new empty image 
		# 
		self.scene = QGraphicsScene(parent=self)  # clear scene
		self.view.setScene(self.scene) 
		self.rubberBandActive = False
		self.setWindowTitle(self.appFileName)
		self.status.setText('Open a new image to show it')
		self.setMenuItems() 
		return
	
	def quitApp(self):
		"""Quit application (program).
		"""
		print( "Close the main window and quit app." )
		self.close()   # the correct way to quit, is as (upper right) window frame symbol "X" 
		return
		
	# Methods for actions on the Scale-menu, which modify the view transform
	def scaleOne(self):
		"""Scale to 1, i.e. set the transform to identity matrix
		"""
		if not self.image.isNull():
			self.view.setTransform(QTransform())  # identity
		return
	
	def scaleUp(self):
		"""Scale up the view by factor set by 'self.scaleUpFactor'
		"""
		if not self.image.isNull():
			self.view.scale(self.scaleUpFactor, self.scaleUpFactor)  
		return
		
	def scaleDown(self):
		"""Scale down the view by factor set by 1.0/'self.scaleUpFactor'
		"""
		if not self.image.isNull():
			self.view.scale(1.0/self.scaleUpFactor, 1.0/self.scaleUpFactor)  
		return
	
	def undoLast(self):
		"""Undo last (edit) operation.
		"""
		(w, h) = (self.prevImage.width(), self.prevImage.height())
		if (w > 0) and (h > 0):
			self.image.swap(self.prevImage)  
			self.showImageOnScene()
			self.setWindowTitle(f"{self.appFileName} : previous image")
			self.status.setText(f"Image, (w,h) = ({self.image.width()},{self.image.height()})")
		# 
		self.setMenuItems()
		return
	
	# Methods for some actions
	def cropStart(self):
		"""Set crop active, rubber band is turned on when left mouse button is pressed
		"""
		if (not self.image.isNull()):
			self.rubberBandActive = True
			self.view.rubberBandRectGiven.connect(self.cropEnd)
			self.status.setText("Use mouse click-and-drag to select crop rectangle")
			self.setMenuItems()
		return
		
	def cropEnd(self, rectangle):
		"""Crop the current image using the input rectangle. 
		A (very) small rectangle should do nothing.
		"""
		if self.rubberBandActive:  
			self.rubberBandActive = False
			self.view.rubberBandRectGiven.disconnect(self.cropEnd)
			p2 = rectangle.topLeft()    # don't need  p3 = rectangle.bottomRight()
			(w, h) = (rectangle.width(), rectangle.height())
			if (w > 8) and (h > 8):
				print( (f"cropEnd(): Rectangle from (x,y)=({p2.x()},{p2.y()}) and (w,h)=({w},{h})") )
				self.prevImage = self.image
				self.image = self.prevImage.copy(p2.x(), p2.y(), w, h)
				self.showImageOnScene()
				self.setWindowTitle( f"{self.appFileName}: Cropped image" )
				self.status.setText(f"Cropped image, (w,h) = ({self.image.width()},{self.image.height()})")
				self.setMenuItems() 
			else:
				self.status.setText(f"Image, (w,h) = ({self.image.width()},{self.image.height()})")
			# 
		return
	
	def resizeImage(self):
		"""Resize the current image and copy (move) it back to current
		"""
		d = ResizeDialog(parent=self)           # create object (but does not run it)
		(newWidth, newHight) = d.getValues()    # display dialog and return values
		if d.result():   # 1 if accepted (OK), 0 if rejected (Cancel)
			print(f"resizeImage(): {newWidth=},  {newHight=}")
			self.prevImage = self.image 
			self.image = self.image.scaled(newWidth, newHight, Qt_IgnoreAspectRatio, Qt_FastTransformation)
			self.showImageOnScene()
			self.setWindowTitle( f"{self.appFileName}: Resized image" )
			self.status.setText(f"Resized image, (w,h) = ({self.image.width()},{self.image.height()})")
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
	
	# functions that need cv2 and self.image has format Format_Grayscale8
	# Each of these pairs of functions are similar to each other
	# the try-functions may be called from dialog, dialog is called from "to"-function
	def tryEdges(self, valK, valS):
		"""This method may be started from the edge dialog 
		to (quickly) show results of new edge filter values.
		"""
		if not self.image.isNull():
			B = qimage2np(self.image).astype(np.float32)
			# B = cv2.GaussianBlur(B, 11, 2.5)  # sizeK and sigma ??
			# Eh = cv2.Sobel(B, ddepth=cv2.CV_16S, dx=0, dy=1, ksize=valK)
			# Ev = cv2.Sobel(B, ddepth=cv2.CV_16S, dx=1, dy=0, ksize=valK)
			# Eh = Eh.astype(np.float32)
			# Ev = Ev.astype(np.float32) 
			Eh = cv2.Sobel(B, ddepth=cv2.CV_32F, dx=0, dy=1, ksize=valK)
			Ev = cv2.Sobel(B, ddepth=cv2.CV_32F, dx=1, dy=0, ksize=valK)
			# print( f"tryEdges: Eh is an array of {Eh.dtype.name}, shape {str(Eh.shape)}" )
			B = np.sqrt( 1 + np.power(Eh,2) + np.power(Ev,2) )
			# B = cv2.Sobel(B, ddepth=cv2.CV_16S, dx=1, dy=1, ksize=valK)  # hmmm
			if (valS > 1):
				a = smoothFilter(len=valS)
				B = cv2.sepFilter2D(B, ddepth=-1, kernelX=a, kernelY=a)
			B = np.floor(B * (255/np.max(B))).astype(np.uint8)
			qimage = np2qimage(B)
			self.showImageOnScene(qimage)  
		#
		return
		
	def toEdges(self):
		"""Show the edge dialog, and process the grayscale image 
		according to the values returned from the dialog.
		Use Sobel filters and separable low-pass filter and find edges.
		If changed the new image is copied to the QImage object, self.image.
		Finally, the updated image, or the original image, is shown on scene.
		"""
		if cv2Exist and (self.image.format() == QImage.Format.Format_Grayscale8):
			#
			d = EdgeDialog(parent=self)   # create object (but does not run it)
			(valK,valS) = d.getValues()   # display dialog, may run tryEdges, and return values
			if d.result():   # 1 if accepted (OK), 0 if rejected (Cancel)
				self.prevImage = self.image
				B = qimage2np(self.image).astype(np.float32)
				Eh = cv2.Sobel(B, ddepth=cv2.CV_32F, dx=0, dy=1, ksize=valK)
				Ev = cv2.Sobel(B, ddepth=cv2.CV_32F, dx=1, dy=0, ksize=valK)
				B = np.sqrt( 1 + np.power(Eh,2) + np.power(Ev,2) )
				if (valS > 1):
					a = smoothFilter(len=valS)
					B = cv2.sepFilter2D(B, ddepth=-1, kernelX=a, kernelY=a)
				# print( f"toEdges: B is an array of {B.dtype.name}, shape {str(B.shape)}" )
				# print( f"         min(B) {np.min(B):8.2f},  max(B) {np.max(B):8.2f}" )
				B = np.floor(B * (255/np.max(B))).astype(np.uint8)
				self.image = np2qimage(B)
				self.setWindowTitle( f"{self.appFileName}: Edge image" )
				self.status.setText(f"Edge image, (w,h) = ({self.image.width()},{self.image.height()})")
			#
			# note the during the dialog an image is shown on scene, now self.qimage should be shown
			self.showImageOnScene()  
			self.setMenuItems()
		#
		return
		
	def tryFilter(self, H, valS):
		"""This method may be started from the filter dialog 
		to (quickly) show results of new filter values.
		"""
		if not self.image.isNull():
			B = qimage2np(self.image).astype(np.float32)
			if len(H): 
				B = cv2.filter2D(B, ddepth=-1, kernel=H)
			if (valS > 1):
				a = smoothFilter(len=valS)
				B = cv2.sepFilter2D(B, ddepth=-1, kernelX=a, kernelY=a)
			B = B - np.min(B)
			B = np.floor(B * (255/np.max(B))).astype(np.uint8)
			qimage = np2qimage(B)
			self.showImageOnScene(qimage) 
		return
		
	def filterImage(self):  # filter (gray scale) image, use FilterDialog to get filter
		"""Show the filter dialog, and filter the (gray scale) image 
		according to the values returned from the dialog.
		OpenCV function cv2.filter2D(..) do the actual work.
		The new image is copied to the QImage object, self.image, if changed.
		Finally, the updated image, or the original image, is shown on scene.
		"""
		if cv2Exist and (self.image.format() == QImage.Format.Format_Grayscale8):
			#
			d = FilterDialog(parent=self)   # create object (but does not run it)
			(H,valS) = d.getValues()   # display dialog and return values
			if d.result():   # 1 if accepted (OK), 0 if rejected (Cancel)
				self.prevImage = self.image
				B = qimage2np(self.image).astype(np.float32)
				if len(H):
					B = cv2.filter2D(B, ddepth=-1, kernel=H)
				if (valS > 1):
					a = smoothFilter(len=valS)
					B = cv2.sepFilter2D(B, ddepth=-1, kernelX=a, kernelY=a)
				B = B - np.min(B)
				B = np.floor(B * (255/np.max(B))).astype(np.uint8)
				self.image = np2qimage(B)
				self.setWindowTitle( f"{self.appFileName}: Filtered image" ) 
				self.status.setText(f"Filtered image, (w,h) = ({self.image.width()},{self.image.height()})")
			#
			self.showImageOnScene() 
			self.setMenuItems()
		#
		return
		
	def tryBinary(self, t=0):
		"""This method may be started from the threshold dialog 
		to (quickly) show results of threshold 't'.
		"""
		if not self.image.isNull():
			A = qimage2np(self.image) # it is already astype(np.uint8)
			# print(f"tryBinary(): {A.dtype=}, {A.ndim=}, {A.shape=}")
			if (t < 2):
				(used_thr,B) = cv2.threshold(A, thresh=1, maxval=255, type=cv2.THRESH_OTSU)
				print(f"tryBinary: The used Otsu threshold value is {used_thr}") 
			else:
				(used_thr,B) = cv2.threshold(A, thresh=t, maxval=255, type=cv2.THRESH_BINARY)
				print(f"tryBinary: The used threshold value is {used_thr}") 
			#
			qimage = np2qimage(B)
			self.showImageOnScene(qimage)  
		return
	
	def toBinary(self):
		"""Show the threshold dialog, and convert gray scale image 
		to a binary image using the returned threshold.
		The current gray scale image, stord in a numpy array, is processed in OpenCV
		The new image is copied to the QImage object, self.image, if changed.
		Finally, the updated image, or the original image, is shown on scene.
		"""
		if cv2Exist and (self.image.format() == QImage.Format.Format_Grayscale8):
			d = ThresholdDialog(parent=self)   # create object (but does not run it)
			t = d.getValues()   # display dialog and return values
			if d.result():   # 1 if accepted (OK), 0 if rejected (Cancel)
				self.prevImage = self.image
				B = qimage2np(self.image) 
				if not (B.dtype == np.uint8):  
					print(f"toBinary(): Warning {B.dtype=}, threshold {t=}")
					B = B.astype(np.uint8)
				#
				if (t < 2):
					(used_thr,B) = cv2.threshold(B, thresh=1, maxval=255, type=cv2.THRESH_OTSU)
					print(f"toBinary: The used Otsu threshold value is {used_thr}") 
				else:
					(used_thr,B) = cv2.threshold(B, thresh=t, maxval=255, type=cv2.THRESH_BINARY)
					print(f"toBinary: The used threshold value is {used_thr}") 
				#
				self.image = np2qimage(B)
				self.setWindowTitle( f"{self.appFileName}: Binary image")
				self.status.setText(f"Binary image, (w,h) = ({self.image.width()},{self.image.height()})")
			#
			self.showImageOnScene()  
			self.setMenuItems()
		#
		return
		
	def tryHoughLines(self, t):
		"""This method may be started from the HoughLines dialog 
		to (quickly) show results of parameters in tuple t.
		"""
		if not self.image.isNull():
			# print("tryHoughLines(): now called using:")
			B = qimage2np(self.image)    # a 2D black-white image should be used as input
			#
			if (len(t) == 5):   # use cv2.HoughLines() to find the lines
				(rho, theta, threshold, nofLines, distLines) = t
				# print( f"argument t = ({rho=}, {theta=}*pi/180, {threshold=}, {nofLines=}, {distLines=})" )
				linesFound = cv2.HoughLines(B, rho=rho, theta=theta*np.pi/180.0, threshold=threshold)
			elif (len(t) == 7): # use cv2.HoughLinesP() to find the lines
				(rho, theta, threshold, minLineLength, maxLineGap, nofLines, distLines) = t
				# print( f"argument t = ({rho=}, {theta=}*pi/180, {threshold=}, " + \
				# 	   f"{minLineLength=}, {maxLineGap=}, {nofLines=}, {distLines=})" )
				linesFound = cv2.HoughLinesP(B, rho=rho, theta=theta*np.pi/180.0, \
						threshold=threshold, minLineLength=minLineLength, maxLineGap=maxLineGap)
			else:
				# print( "tryHoughLines: argument 't', dialog response, has not expected length." )
				linesFound = None
			#
			if isinstance(linesFound, np.ndarray):
				print(f"linesFound is a numpy array of ndim={linesFound.ndim}, shape={linesFound.shape} and dtype={linesFound.dtype}")
				linesToDraw = linesFound[:min(nofLines,linesFound.shape[0])]
				imgBGR = cv2.cvtColor(B, cv2.COLOR_GRAY2BGR)  # and result shown in a BGR image
				draw_lines(linesToDraw, imgBGR)
				self.showImageOnScene( np2qimage(imgBGR) )   
		return
	
	def findHoughLines(self):
		"""Show the HoughLines dialog, and indicate where lines where found.
		The current binary image, stored in a numpy array, is processed in OpenCV
		and result is put back into self.image and shown in scene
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
				d = HoughLinesDialog(self)
				t = d.getValues()   # display dialog and return values
				if d.result():   # 1 if accepted (OK), 0 if rejected (Cancel)
					self.prevImage = self.image
					imgBGR = cv2.cvtColor(B, cv2.COLOR_GRAY2BGR)
					if (len(t) == 5):   # use cv2.HoughLines() to find the lines
						(rho, theta, threshold, nofLines, distLines) = t
						print(f"argument t = ({rho=}, {theta=}*pi/180, {threshold=})")
						linesFound = cv2.HoughLines(B, rho=rho, theta=theta*np.pi/180.0, threshold=threshold)
					elif (len(t) == 7):  # use cv2.HoughLinesP() to find the lines
						(rho, theta, threshold, minLineLength, maxLineGap, nofLines, distLines) = t
						print(f"argument t = ({rho=}, {theta=}*pi/180, {threshold=}, {minLineLength=}, {maxLineGap=})")
						linesFound = cv2.HoughLinesP(B, rho=rho, theta=theta*np.pi/180.0, \
								threshold=threshold, minLineLength=minLineLength, maxLineGap=maxLineGap)
					else:
						print( "tryHoughLines: argument 't', dialog response, has not expected length." )
						linesFound = None
					#
					if isinstance(linesFound, np.ndarray):
						print(f"linesFound is a numpy array of ndim={linesFound.ndim}, shape={linesFound.shape} and dtype={linesFound.dtype}")
						linesToDraw = linesFound[:min(nofLines,linesFound.shape[0])]
						draw_lines(linesToDraw, imgBGR)
						self.image = np2qimage(imgBGR) 
						self.setWindowTitle( f"{self.appFileName}: Find lines " + \
								f"shows {linesToDraw.shape[0]} lines, " + \
								f"found {linesFound.shape[0]} lines." )
						self.status.setText(f"Image with lines, (w,h) = ({self.image.width()},{self.image.height()})")
					else:
						self.setWindowTitle( f"{self.appFileName} : Unexpected result from HoughLines." )
					#
				#
				# it is important to do the two lines below also if Cancel was pressed in dialog
				self.showImageOnScene()
				self.setMenuItems()
		return
	
	def printInfo(self):
		"""Print some general (debug) information for the main window and the image.
		"""
		print("MainWindow.printInfo(): line 805 in appImageViewer1.py" )
		print(f"This code in {_appFileName} by {_author} date {_version}. OpenCV is" + (" ok." if cv2Exist else " NOT ok") )
		print(f"imagePath            = {str(imagePath)}" )
		print("Print some elements of MainWindow(QMainWindow) object.")
		print(f"self                 = {str(self)}" )
		print(f"  .parent()          = {str(self.parent())}" )
		print(f"  .appFileName       = {str(self.appFileName)}" )
		print(f"  .pos()             = {str(self.pos())}" )
		print(f"  .size()            = {str(self.size())}" )
		print(f"  .rubberBandActive  = {str(self.rubberBandActive)}" )
		print(f"  .scaleUpFactor     = {str(self.scaleUpFactor)}" )
		#
		print(f"self.view          = {str(self.view)}" )
		print(f"  .parent()          = {str(self.view.parent())}" )
		print(f"  .scene()           = {str(self.view.scene())}" )
		print(f"  .pos()             = {str(self.view.pos())}" )
		print(f"  .size()            = {str(self.view.size())}" )
		t = self.view.transform()
		print(f"  .transform()       = {str(t)}" )
		print(f"    .m11, .m12, .m13   = [{t.m11():5.2f}, {t.m12():5.2f}, {t.m13():5.2f}, " )
		print(f"    .m21, .m22, .m23   =  {t.m21():5.2f}, {t.m22():5.2f}, {t.m23():5.2f}, " )
		print(f"    .m31, .m32, .m33   =  {t.m31():5.2f}, {t.m32():5.2f}, {t.m33():5.2f} ]" )
		print(f"self.scene         = {str(self.scene)}" )
		print(f"  .parent()          = {str(self.scene.parent())}" )
		print(f"  .sceneRect()       = {str(self.scene.sceneRect())}" )
		print(f"  number of items    = {len(self.scene.items())}" )
		if len(self.scene.items()):
			print(f"  first item         = {str(self.scene.items()[0])}" )
		print(f"self.prevImage     = {str(self.prevImage)}" )
		print(f"self.image         = {str(self.image)}" )
		if not self.image.isNull():
			print(f"  .size()            = {str(self.image.size())}" )
			print(f"  .width()           = {str(self.image.width())}" )
			print(f"  .height()          = {str(self.image.height())}" )
			print(f"  .depth()           = {str(self.image.depth())}" )
			print(f"  .hasAlphaChannel() = {str(self.image.hasAlphaChannel())}" )
			print(f"  .format()          = {self.image.format()}" )
		#end if image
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
	
