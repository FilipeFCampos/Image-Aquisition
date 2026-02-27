#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 
# ../ELE610/py3/funMyTools.py
#  Some (general) functions that may be used in my python files 
#
#  Functions: argsort               as numpy argsort, here on a list 
#             is_url                return True if string is a valid URL
#             printArray            print a numpy array
#             printValueName        print value (variable) and name (a given string)
#             printElements, whos   print the the elements of a variable
#             uniqueRandomKinL      numpy array of K unique integers, each in range(L) 
#             dictionaryProperties  print and return dictonary (2D array) general properties
#    
#  Karl Skretting, UiS, March 2025
#  KS Dec. 2025: added dictionaryProperties and corrected some errors 

_fileName = "funMyTools.py"
_author = "Karl Skretting, UiS"  
_version = "2025-12-15"             # "yyyy-mm-dd"

# common:
import sys
import re 
from math import ceil
import numpy as np
from urllib.parse import urlparse


def argsort(seq):
	""" Returns the indices that would sort 'seq' similar to np.argsort()
	if 'seq' is not sortable this function tries to sort on str(element)
	return 'idx' as a list of integers, where: (seq[idx[i]] <= seq[idx[i+1]])
	"""
	try:
		idx = sorted(range(len(seq)), key=seq.__getitem__)
	except:  
		# try sorting as strings
		sseq = []
		for s in seq: 
			try:
				sseq.append(str(s))
			except:
				print(f"argsort(): Ignore element {s}")
			#
		#
		idx = sorted(range(len(sseq)), key=sseq.__getitem__)
	#
	return idx
	
def is_url(string):
	try:
		result = urlparse(string)
		return all([result.scheme, result.netloc])
	except ValueError:
		return False

def printArray(X, name='printArray(X,..): X is', format_num=None, maxN=10):  
	""" Print ndim and shape of ndarray and some elements (if ndim <= 2)
	the function should work for dtype.kind in "biuf" (not in "cmMOSUV")
	arguments:   X - a numpy array
	          name - just a string that is printed, usually the name of the numpy array
	    format_num - Number format for array elements, a string like "%10.6f "
	          maxN - max number of elements to print in each dimension,  default 10
	                 If there is more than maxN elements in any dimension then
	                 the int((maxN-2)/2) first and last elements for that dimension is printed  
	                 if maxN == 0 only one line is printed (no values)
	  
	ex:  from funMyTools import printArray
	     printArray(X[:22,1].T, maxN=16, format_num='%6.3f ')
	     printArray(img[500:600,800:900,1],'img[500:600,800:900,1]',format_num='%3i ',maxN=20)
	"""
	if not (type(X) == np.ndarray):
		print( f"{name} is not a numpy array, {type(X)=}" )
		return
	#
	if (maxN <= 0):
		print( f"{name} is a numpy array with ndim={X.ndim}, shape={X.shape}, dtype={X.dtype}" )
		return
	#
	print( f"{name} ndim={X.ndim}, shape={X.shape}, dtype={X.dtype}, and values are:" )
	#
	# see: https://numpy.org/doc/stable/reference/generated/numpy.dtype.kind.html#numpy.dtype.kind 
	if X.size and (X.dtype.kind in "biuf"):   # the prepared data types
		if (format_num == None):
			if (X.dtype.kind == 'b'):
				format_num = "%d "
			elif (X.dtype == np.uint8):
				format_num = "%3d "
			elif (X.dtype == np.int8):
				format_num = "%4d "
			elif (X.dtype.kind == 'i'):
				length = ceil(np.log10(max(1+np.max(X).astype(np.float64),1-np.min(X).astype(np.float64)))) + 1
				format_num = f"%{length:d}d "
			elif (X.dtype.kind == 'u'):
				length = ceil(np.log10(1+np.max(X).astype(np.float64))) + 1
				format_num = f"%{length:d}d "
			else: # (X.dtype.kind == 'f'):
				if (np.max(X) >= 100000) or (np.min(X)<= -10000):
					format_num = "%10.1f "
				if (np.max(X) >= 1000) or (np.min(X)<= -100):
					format_num = "%10.3f "
				else:
					format_num = "%10.6f "
			# end each data type b,i,u,f
		# end if (format_num == None)
		#
		# a prepared data type and format_num is given or set above
		if (X.ndim == 1): _printArray1D(X, format_num, maxN)
		if (X.ndim == 2): _printArray2D(X, format_num, maxN)
		if (X.ndim > 2): print(X)  # ignore format_num
		#
	else: #  (X.dtype.kind in "cmMOSUV"):   
		print(X)  # will do, ignore format_num
	#
	return
#end of def printArray(X, name)

def _printArray1D(X, fmt, maxN):
	maxN2 = int((maxN-2)/2)
	N = X.shape[0]
	if (N <= maxN):
		format_string = '  [' + (fmt*N) + ']'
		print(format_string % tuple(X.tolist()))
	else:
		format_string = '  [' + (fmt*maxN2) + ' ... ' + (fmt*maxN2) + ']'
		print(format_string % tuple(X[:maxN2].tolist() + X[-maxN2:].tolist()))
	return

def _printArray2D(X, fmt, maxN):
	(L,N) = X.shape
	if (L == 1): 
		_printArray1D(X[0,:], fmt, maxN)
	else:  # X has two or more rows
		maxN2 = int((maxN-2)/2)
		# first row
		if (N <= maxN):
			format_string = '  [' + (fmt*N)
			print(format_string % tuple(X[0,:].tolist()))
		else:
			format_string = '  [' + (fmt*maxN2) + ' ... ' + (fmt*maxN2)
			print(format_string % tuple(X[0,:maxN2].tolist() + X[0,-maxN2:].tolist()))
		#end if
		#
		# middle rows
		if (L <= maxN):
			if (N <= maxN):
				format_string = '   ' + (fmt*N)
				for k in range(1,L-1):
					print(format_string % tuple(X[k,:].tolist()))
			else:
				format_string = '   ' + (fmt*maxN2) + ' ... ' + (fmt*maxN2)
				for k in range(1,L-1):
					print(format_string % tuple(X[k,:maxN2].tolist() + X[k,-maxN2:].tolist()))
			#
		else:
			if (N <= maxN):
				format_string = '   ' + (fmt*N)
				for k in range(1,maxN2):
					print(format_string % tuple(X[k,:].tolist()))
				print('     ... ')
				for k in range(-maxN2,-1):
					print(format_string % tuple(X[k,:].tolist()))
			else:
				format_string = '   ' + (fmt*maxN2) + ' ... ' + (fmt*maxN2)
				for k in range(1,maxN2):
					print(format_string % tuple(X[k,:maxN2].tolist() + X[k,-maxN2:].tolist()))
				print('     ... ')
				for k in range(-maxN2,-1):
					print(format_string % tuple(X[k,:maxN2].tolist() + X[k,-maxN2:].tolist()))
			#
		#
		# last row
		if (N <= maxN):
			format_string = '   ' + (fmt*N) + ']'
			print(format_string % tuple(X[-1,:].tolist()))
		else:
			format_string = '   ' + (fmt*maxN2) + ' ... ' + (fmt*maxN2) + ']'
			print(format_string % tuple(X[-1,:maxN2].tolist() + X[-1,-maxN2:].tolist()))
		#end if
	#end if
	return
	
def printValueName( v, name ):
	""" Print a variable name, type and (part of) its value.
	Only one line is used, up to nameLen=20 chars for name 
	Arguments are:
	v      the actual variable, i.e. the value  
	name   should be a string, usually the name of the variable
	"""
	nameLen = 20   
	if not ((type(name) == str) and len(name)):
		raise ValueError("printValueName(): argument 'name' not a string with len(name)")
	#
	jName = name[:min(nameLen,len(name))].ljust(nameLen)  # len(jName) == nameLen
	jType = str(type(v))[8:-2].ljust(9)             # len(jType) >= 9
	if isinstance(v, (bool,int,float,complex)):
		print( f"{jName} {jType} : {v}" )
	elif isinstance(v, (list,dict,tuple,set)):
		print( f"{jName} {jType} : ", end='' )
		if len(v) < 20:  # short container
			v_string = str(v)
		else:
			v_string = ''
		#
		if (len(v) < 20) and (len(v_string) < 50):
			print(v_string)
		else:
			print( f"{len(v)} elements" )
	elif isinstance(v, np.ndarray):
		jDtype = (v.dtype.name+',').ljust(12)   
		print( f"{jName} ndarray of {jDtype} ndim: {v.ndim}, shape: {str(v.shape)}" )
	elif isinstance(v, str):
		i1 = v.find('\n')
		if (i1 >= 0): 
			v1 = v[:min(i1,52)]
		else:
			v1 = v[:min(len(v),52)]
		try: 
			print( f"{jName} {jType} len={len(v):4d} : {v1} {('...' if len(v)>len(v1) else '')}" )
		except UnicodeEncodeError:
			print( 'UnicodeEncodeError:  Perhaps string contains unprintable character.' )
	else:   # (bytes, bytearray, class, ...)
		sv = " ".join(str(v).split())  # string value
		if (sv.find('\n')>=0):
			sv = sv[:sv.find('\n')] + ',..'  # only first line
		if (len(sv) > (90 - nameLen - len(jType))):  
			sv = sv[:(90 - nameLen - len(jType))] + ' ...'
		#
		try:
			i = len(v)   # not all classes has a length, may cause error
			print( f"{jName} {jType} len={i:4d} : {sv}" )
		except:
			print( f"{jName} {jType} : {sv}" )
	#
	return

def printElements( a=None, name='', *, show_hidden=False, mask_name='', var_type='mfv' ):
	""" Print the the elements of a variable, typically a container,
	in a more reader friendly format than the simple: print( a ).
	Some additional arguments can be used to restrict which elements to print.
	Input:
	  a             typically a container like a list or a dict
	  name          name of variable 'a' (or any text), will be printed on first line
	  show_hidden   a boolean to indicate if hidden names, i.e. start with '_', should be included
	  mask_name     a regular expression (re) that may be given to match the name ('a' a dictionary)
	    ex: '[an]', for more see: https://docs.python.org/3/library/re.html
	  var_type      a string indicating which variable to include when 'a' is a dictionary: 
	    'm' (module), 'f' (most functions or methods), 'v' (other variables), 
	    's' (string), 'l' (list), 'd' (dict) and 'n' (numpy array)
	    'mfv' is all, 'ld' is list and dict, 'mn' is modules and numpy arrays
	Examples:
	printElements( aDict )
	printElements( aList )
	printElements( vars() )    # content in workspace
	printElements()            # also content in workspace, Python version >= 3.7
	printElements( vars(sys), show_hidden=True )  # content of 'sys'
	printElements( vars(), mask_name='[ac]' )     # content in workspace, that starts with 'a' or 'c'
	printElements( var_type='v' )                 # only variables in workspace
	"""
	if (a == None): 
		if (sys.version_info.major == 3) and (sys.version_info.minor >= 7):
			# this may also work with older versions, but I have not tested it
			a = sys._getframe(1).f_locals   
			if not len(name):
				name = "local variables in context where function is used"
		else:
			print( "printElements(): use 1 argument, ex: printElements( aDict )" )
			return
	#
	if not len(name): name = "argument 'a'"
	try:
		lstring = f"len()={len(a)}"
	except:
		lstring = "len() gives error"
	print( f"\nprintElements(): {name}, type()={type(a)}, {lstring}" )
	#
	if (type(a) == dict):
		l_keys = list(a.keys())
		s_keys = []
		for k in l_keys: 
			s_keys.append(str(k))
		idx = argsort(s_keys)   # sort keys as string
		# set idx[i] = -1 if element should not be printed, thus exclude instead of include!
		for n in range(len(idx)): 
			k = l_keys[idx[n]]  # the key (in sorted order)
			s = s_keys[idx[n]]  # the key as string
			isFunc = str(type(a[k])).find('func') >= 0
			isModule = (type(a[k]) == type(sys))
			#
			if (not show_hidden) and (s[0] == '_'): idx[n] = -1
			if len(mask_name) and (not re.match(mask_name, s)): idx[n] = -2
			if (idx[n] >= 0) and ( not ( \
			     (('m' in var_type) and isModule) or \
			     (('f' in var_type) and isFunc) or \
			     (('v' in var_type) and (not (isModule or isFunc))) or \
			     (('s' in var_type) and (type(a[k]) == str)) or \
			     (('l' in var_type) and (type(a[k]) == list)) or \
			     (('d' in var_type) and (type(a[k]) == dict)) or \
			     (('n' in var_type) and (type(a[k]) == np.ndarray)) \
			                              ) ):
				idx[n] = -3
			#
		#
		if ('m' in var_type):  # print modules first 
			for i in [x for x in idx if x >= 0]:
				k = l_keys[i]  # the key
				s = s_keys[i]  # the key as string
				isModule = (type(a[k]) == type(sys))
				if isModule: printValueName(a[k], s)
		if ('f' in var_type):   
			for i in [x for x in idx if x >= 0]:
				k = l_keys[i]  # the key
				s = s_keys[i]  # the key as string
				isFunc = str(type(a[k])).find('func') >= 0
				if isFunc: printValueName(a[k], s)
		# now list the other elements
		for i in [x for x in idx if x >= 0]:
			k = l_keys[i]  # the key
			s = s_keys[i]  # the key as string
			isFunc = str(type(a[k])).find('func') >= 0
			isModule = (type(a[k]) == type(sys))
			if not (isFunc or isModule): printValueName(a[k], s)
	elif (type(a) in (list,tuple,set)):
		stv = str(type(a))   # typically: <class 'type name'>
		if (len(stv) > 10):
			stv = stv[8:-2]   # only type name
		if (len(a) > 20):
			# print( f"print the 5 first and 5 last elements in input of type {stv}" )
			if (type(a) == set):  # set is not iterable
				for (element,k) in zip(a,range(len(a))):
					printValueName(element, f"element")
					if k > 10:
						print(' ... ')
						break
			else:
				for k in range(5):
					printValueName(a[k], f"element {k:6d}")
				print(' ... ')
				for k in [len(a)-5,len(a)-4,len(a)-3,len(a)-2,len(a)-1]:
					printValueName(a[k], f"element {k:6d}")
		else:
			# print( f"print the {len(a)} elements in input of type {stv}:" )
			if (type(a) == set):  # set is not iterable
				for (element,k) in zip(a,range(len(a))):
					printValueName(element, f"element")
			else:
				for k in range(len(a)):
					printValueName(a[k], f"element {k:6d}")
	else:
		printValueName(a, "argument 'a' is")
	#
	return
	
whos = printElements  # because I used the whos function in Matlab for many years and 
                      # the function printElements above is quite similar
	
def uniqueRandomKinL(K,L):
	""" return idx as K unique random integers each in range(L)
	idx = uniqueRandomKinL(K,L)  # idx a numpy array
	"""
	if (32*K < L):
		while True:
			idx = np.unique(np.random.randint(0,L,2*K))
			if (len(idx) >= K): break
		idx = idx[np.argsort(np.random.rand(len(idx)))][:K]
	elif (K <= L):
		idx = np.argsort(np.random.rand(L))[:K]
	else:  
		raise ValueError(f"{K=} > {L=} so K unique random integers each in range(L) is impossible.")
	#
	return idx
	
def dictionaryProperties(D, verbose=0, makeplot=False):
	""" Find, print, and return some properties for matrix/dictionary/frame D
	D should be of shape (K,N) where normally K >= N (and atoms span space R^N),
	K is number of atoms and N is dimensionality.
	if verbose <= 0 don't print anything, 
	if verbose > 0 print results
	if verbose > 1 and N==16 and K==32: also plot 1D atoms 
	"""
	if not isinstance(D, np.ndarray):
		if verbose: print("dictionaryProperties(): Input D is NOT a numpy array")
		return {'type': type(D)}
	if (D.ndim != 2):
		if verbose: print("dictionaryProperties(): Input D is NOT a 2D array")
		return {'ndim': D.ndim, 'size': D.size}
	#
	(K,N) = D.shape
	atom_2norms = np.sqrt((D*D).sum(axis=1))
	normalizedD = (abs(min(atom_2norms) - 1.0) + abs(max(atom_2norms) - 1.0)) < 1e-8
	# G = D @ D.T   # Gram matrix of D, G[i,j] = cos( beta_ij ), shape: (K,K)
	# in general below, mu = cos(beta), beta is angle (in degrees) between two atoms
	# the mu and beta values should be as in my Matlab function dictprop()
	muAll = np.abs((D @ D.T) - np.eye(K)).max(axis=0)  # shape: (K,) 
	betaAll = np.arccos(muAll)*180.0/np.pi  # angle of atom to closest neighbor
	muMax = muAll.max()      # Elad called this property simply mu, cosine of smallest angle
	betaMin = betaAll.min()  # == np.arccos(muMax)*180.0/np.pi
	muAvg = muAll.mean()
	betaAvg = betaAll.mean()   # not == np.arccos(muAvg)*180.0/np.pi
	# S = D.T @ D   # frame operator, shape: (N,N)
	# as on: https://en.wikipedia.org/wiki/Frame_(linear_algebra)
	# analysis operator is left multiplication of D: D @ x, where x.shape is (N,)
	lam = np.linalg.eigvalsh(D.T @ D)
	A = lam.min()
	B = lam.max()
	muRMS = np.sqrt((lam**2).sum())/K   # should also be RMS of (all entries in) G
	betaRMS = np.arccos(muRMS)*180.0/np.pi
	#
	prop = {'K':K,             'K_text':'Number of atoms, D.shape=(K,N)', \
	        'N':N,             'N_text':'Dimensionality of atom space', \
	        'normalized':normalizedD, \
	        'lambda':lam,      'lambda_text':'Eigenvalues of frame operator (D.T @ D)', \
	        'muAll':muAll,     'muAll_text':'Cosine of angle of atom to closest neighbor', \
	        'betaAll':betaAll, 'betaAll_text':'Angle in degrees of atom to closest neighbor', \
	        'muMax':muMax,     'muMax_text':'Cosine of smallest angle between two atoms (mu)', \
	        'betaMin':betaMin, 'betaMin_text':'Smallest angle between two atoms', \
	        'muAvg':muAvg,     'muAvg_text':'Average of muAll, muAll.mean()', \
	        'betaAvg':betaAvg, 'betaAvg_text':'Average of betaAll, betaAll.mean()', \
	        'muRMS':muRMS,     'muRMS_text':'RMS of all cos(beta_ij)=np.sqrt(((D@D.T)**2).mean())', \
	        'betaRMS':betaRMS, 'betaRMS_text':'Angle in degrees for muRMS', \
	        'A':A,             'A_text':'Lower frame bound', \
	        'B':B,             'B_text':'Upper frame bound' }
	#
	if (verbose > 0): 
		print("dictionaryProperties(): ")
		if normalizedD:
			print("  dictionary is normalized, i.e. 2-norm of all atoms is 1.00")
		else:
			print("  dictionary is NOT normalized, min 2-norm for atoms is {min(atom_2norms):.3f} and max is {max(atom_2norms):.3f}")
		print(f"  K, N     {K}, {N}  K is number of atoms, N is dimensionality of atoms, D.shape=(K,N)")
		print(f"  A, B     {A:.6f}, {B:.3f}  lower and upper frame bounds") # , smallest and largest eigenvalues of frame operator
		print(f"  betaMin  {betaMin:6.3f}  smallest angle between two atoms [degrees]")
		print(f"  betaAvg  {betaAvg:6.3f}  average of smallest angles for all atoms, muAll.mean() [degrees]")
		print(f"  betaRMS  {betaRMS:6.3f}  angle for muRMS, average (of cosines) for all angles [degrees]")
		# printElements(prop,'Properties of D')
		printArray(lam, 'lambda, eigenvalues of (D.T @ D)')
		printArray(betaAll, 'betaAll [degrees], angle to closest atom')
		printArray(muAll, 'muAll, cos(betaAll)')
	#
	if (verbose > 1) and (N == 16) and (K == 32):
		import matplotlib.pyplot as plt
		plt.figure(figsize=(7, 7))
		dx = np.arange(0,N/20,1/20)
		for k in range(8): 
			for m in range(4):
				plt.plot(dx+k, 1.0*(4-m)+D[k+8*m,:], 'b-')
		plt.title( "32 atoms" )
		# plt.grid()
		# fig.savefig('temp.png')
		plt.show()
	#
	return prop
	
	