#!/usr/bin/env python3
# -*- coding: utf-8 -*-  (no Byte Order Mark, BOM)
#
# ../ELE610/py3/mySystem.py 
#
# This file defines variables to reflect (my) PC setup and (my) Python setup.
# Some variables indicate which Python packages that are available, i.e. Numpy, OpenCV and Qt.
# This may vary with the Anaconda environment activated. They are:
#   npExist, cv2Exist, qt5Exist, qt6Exist, qtChartExist       each is True or False
# The file also contains some function:  
#   findMyDropbox, findMyImageFile
# and some other variables that indicate where (my) files are stored locally: 
#   gpxPath, imagePath
#
# Karl Skretting, UiS
# October 2025  (KS):   Made file based on myTools.py, copied to  myTools.Okt25
#
# Example on how to use file:
#   >>> from mySystem import findMyDropbox, cv2Exist, qt5Exist, qt6Exist, qtChartExist, gpxPath, imagePath
# Test:
#   ..\py3>python mySystem.py Kåre Åse    # a simple test

_fileName = "mySystem.py"
_author = "Karl Skretting, UiS" 
_version = "2025.10.31"      # "yyyy.mm.dd"

import sys
import os    # ex: os.name is used
import re 
from pathlib import Path

npExist = False
cv2Exist = False
# mplExist      ? for matplotlib ?
# scipyExist    ?
qt5Exist = False
qt6Exist = False
qtChartExist = False
try:
	import numpy as np
	npExist = True
except ImportError:
	pass

try:
	import cv2
	cv2Exist = True    
except ImportError:
	pass
	
# now check Qt  #  Qt6 documentation: https://doc.qt.io/qt-6/classes.html 
try:
	from PyQt6.QtCore import Qt
	qt6Exist = True   
except:
	pass
#
if not qt6Exist:
	try:
		from PyQt5.QtCore import Qt
		qt5Exist = True   
	except:
		pass
# 
# also check for QtChart
if qt6Exist:
	try:
		from PyQt6.QtCharts import QChart
		qtChartExist = True
	except ImportError:
		pass
elif qt5Exist:
	try:
		from PyQt5.QtChart import QChart
		qtChartExist = True
	except ImportError:
		pass
# end if

print(f"\n** {_fileName}: versjon {_version},  {_author}")
print(f"Python {sys.version} on {sys.platform}\n{npExist=}, {cv2Exist=}, {qt5Exist=}, {qt6Exist=}, {qtChartExist=}")

# File locations 
def DBpath( navn='' ):
	"""This function is depreciated, rather use: findMyDropbox
	Now, from October 2025, this function just do: return findMyDropbox(subdir=navn)
	"""
	return findMyDropbox(subdir=navn)
	
def findMyDropbox(subdir=''):
	"""Returns the path to my personal Dropbox directory as a Path object.
	If a string argument is given, this may be a subdirectory in my Dropbox.
	Some 'short names' can be used as well: 
	  'm610' (Matlab-files for ELE610)
	  'm620' (Matlab-files for ELE620)
	  'py' or 'py3' (Python-files for ELE610)
	  'l610' or 'ele610' (LaTeX-files for ELE610)
	The directory is returned as a Path object.
	If the subdirectory is not found the Dropbox directory is returned,
	if my Dropbox is not found Path.cwd() is returned.
	
	Examples:
	  p = findMyDropbox() 
	  p = findMyDropbox( 'Matlab/ele610' )   or   
	  p = findMyDropbox( 'Matlab\\ele610' ) 
	"""
	if (len(subdir) >= 2):  # replace short name by subdir
		if   subdir.lower() == 'turkart': subdir = 'TurKart'
		elif subdir.lower() == 'm610':    subdir = 'Matlab/ele610'
		elif subdir.lower() == 'm620':    subdir = 'Matlab/ele620'
		elif subdir[:2].lower() == 'py':  subdir = 'ELE610/py3'
		elif subdir.lower() == 'l610':    subdir = 'ELE610/2025H'
		elif subdir.lower() == 'ele610':  subdir = 'ELE610/2025H'
		elif subdir.lower() == 'l310':    subdir = 'ELE310/2025'
		elif subdir.lower() == 'ele310':  subdir = 'ELE310/2025'
	#
	# check if location is ../Dropbox/..  
	pD = [a for a in Path.cwd().parents if str(a)[-7:] == 'Dropbox']
	if not len(pD): 
		pD = [a for a in Path.home().iterdir() if a.is_dir() and str(a)[-7:] == 'Dropbox']
	if not len(pD):
		print( "findMyDropbox(): Can't locate Dropbox directory, try Documents" )
		pD = [a for a in Path.cwd().parents if str(a)[-9:] == 'Documents']
	if not len(pD):
		pD = [a for a in Path.home().iterdir() if a.is_dir() and str(a)[-9:] == 'Documents']
	#
	if len(pD):   # assume pD[0] is my Dropbox directory (or Documents)
		if len(subdir) and (pD[0] / subdir).is_dir():   
			myPath = pD[0] / subdir
		else:
			myPath = pD[0]
		# 
		if not myPath.is_dir():  
			print( f"findMyDropbox(): {subdir} not found as a directory in my Dropbox." )
			myPath = pD[0] 
	else:
		myPath = Path.cwd()
		print( "findMyDropbox(): Can't locate Dropbox or Documents, returns " + str(myPath) )
	#
	return myPath

def findMyImageFile(fn: str | Path) -> Path:
	"""Look for file as given by fn, a string or Path object, in some directories
	where images may be stored. Don't check if the file is actually an image, 
	nor that the file name has a suffix common for image files.
	If the file is not found, i.e. not fn.is_file(), fn (as a Path object) is returned anyway.
	"""
	if isinstance(fn, str): fn = Path(fn) 
	if not isinstance(fn, Path): fn = Path.cwd()   # 
	#
	if not fn.exists(): # not an existing file or directory 
		dList = [Path.cwd(), imagePath, Path.home(), findMyDropbox('ELE610/fig')]
		dList.extend([d for d in imagePath.iterdir() if d.is_dir()])
		name = fn.name 
		for d in dList:
			if (d / name).is_file():
				fn = d / name
				break
			if (d / fn).is_file():
				fn = (d / fn).resolve()
				break
	#
	return fn

imagePath = Path("\\\\FIL03\\emp01\\2900780\\Documents\\My Pictures")
if not imagePath.exists(): imagePath = Path.cwd()
print(f"Some image files may be in directory: imagePath = {str(imagePath)}")
#
gpxPath = findMyDropbox('turkart')      # Dropbox path where my gpx-files are stored 
print(f"My gpx-files may be in directory: gpxPath = {str(gpxPath)}")

# *********************** TEST functions ************************* #

def test01(arg):
	print("test01(): arguments passed to test function, and print of 'æøåÆØÅ'" )
	name = 'Karl'
	print( 'Hei og hopp', name )
	for name in arg[1:]:
		print( 'Hei også til', name )
	return
	
if __name__ == '__main__':
	test01(sys.argv)
	pass

