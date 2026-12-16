#!/usr/bin/env python
#########################################################################
#		  Created by: Akshat Tripathi				 #
#		University of Texas @ Arlington				 #
#########################################################################

"""
Script:

  multiple_marx_simulation
"""

import os, string, tarfile, time, sys, urllib
from subprocess import check_output, Popen, call
from shutil import copy
from lightcurves import *

try:
	from ciao_contrib.runtool import *
except ImportError:
	print "ERROR importing CIAO module: Make sure that ciao is running"
	sys.exit(1)

while True:
	remnant = str(raw_input("\nEnter the name of the folder for the script to save all its output to: "))
	if ("(" in remnant or ")" in remnant or " " in remnant or (not remnant)):
		print "Enter a valid name (must not contain ')' or '(' or a space)"
		pass
	else:
		break

if os.path.isdir(remnant):
	print "\nDirectory already exists"
else:
	print "\nCreating a directory for " + remnant
	os.mkdir(remnant)

print "\nChaning the permission for " + remnant + " to 777"
os.chmod(remnant, 0o777)

currentDirectory = os.path.dirname(os.path.realpath(__file__))
directoryFiles = os.listdir(os.path.dirname(os.path.realpath(__file__)))

while True:
	directoryFiles = os.listdir(os.path.dirname(os.path.realpath(__file__)))
	filesNum = range(0, len(directoryFiles))
	i=0
	for eachFile in directoryFiles:
		if eachFile[0:7] == "package":
			print "\nMoving " + eachFile + " into " + remnant
			os.rename(currentDirectory + "/" + eachFile, currentDirectory + "/" + remnant + "/" + eachFile)
			print "\nChanging the current working directory to " + currentDirectory + "/" + remnant
			os.chdir(currentDirectory + "/" + remnant)
			filesNum[i] = 1
		else:
			filesNum[i] = 0
		i += 1
	if 1 in filesNum:
		break
	else:
		raw_input("\nERROR: Package file not found, make sure that you have the file you downloaded from Webchaser in the directory where the rest of the files are, including marx_simulation.py and then hit enter")

for everyFile in directoryFiles:
	if everyFile[0:7] == "package":
		print "\nExtracting " + everyFile
		tarFile = tarfile.open(str(everyFile))
		tarFile.extractall()
		tarFile.close()

directoryFiles = os.listdir(os.path.dirname(os.path.realpath(__file__)))

for files in directoryFiles:
	if files[0:7] == "package":
		print "\nRemoving the tarfile " + files
		os.remove(files)

obsDirs = os.listdir(os.path.dirname(os.path.realpath(__file__)))

cleanFiles = {}
bpixFiles = {}
asolFiles = {}
mskFiles = {}

print "\nMaking the combined obsID directory"
os.mkdir("combinedObs")

copy("../marx.par", ".")
copy("../marxasp.par", ".")
copy("../marxpileup.par", ".")
copy("../marxflux", ".")
copy("../plaw.p", ".")
copy("../plaw_bb.p", ".")

for obsID in obsDirs:
	print "\nChaning permissions & gunzipping all the files and folders in " + obsID
	print "\nChaning the current working directory to " + os.getcwd() + "/" + obsID + "\n"
	os.chdir(obsID)
	for root, folders, files in os.walk(os.getcwd()):
		print "Chaning permission of " + root + " to 777..."
		os.chmod(root, 0o777)
		for oneFile in files:
			print "Changing permission of " + root + "/" + oneFile + " to 777"
			os.chmod(root + "/" + oneFile, 0o777)
			if oneFile[-3:] == ".gz":
				print "Running gunzip on " + root + "/" + oneFile
				check_output(["gunzip", root + "/" + oneFile])
		for folder in folders:
			print "Changing permission of " + root + "/" + folder + " to 777"
			os.chmod(root + "/" + folder, 0o777)
	print "\nPunlearning chandra_repro"
	chandra_repro.punlearn()

	print "\nRunning chandra_repro with verbose=1 (results will be displayed after the command has been executed)"
	print chandra_repro(verbose=1)

	print "\nChanging the current working directory to " + os.getcwd() + "/repro"
	os.chdir(os.getcwd() + "/repro")

	os.chdir("../../")
	if "box.reg" in os.listdir(os.path.dirname(os.path.realpath(__file__))):
		os.chdir(os.getcwd() + "/" + str(obsID) + "/repro")
		copy("../../box.reg", os.getcwd())
	else:
		os.chdir(os.getcwd() + "/" + str(obsID) + "/repro")

	directoryFiles = os.listdir(os.path.dirname(os.path.realpath(__file__)))

	for eventFile in directoryFiles:
		if "evt2.fits" in eventFile:
			evt2File = eventFile
			break

	os.chdir("../../")
	if not "box.reg" in os.listdir(os.path.dirname(os.path.realpath(__file__))):
		os.chdir(os.getcwd() + "/" + str(obsID) + "/repro")
		print "\nPlease make a box.reg region around the remnant and save the region as box.reg with coordinates set to ciao, fk5"

		while True:
			try:
				Popen("ds9 " + evt2File, shell=True).wait()
				print "\nCopying box.reg to the combinedObs directory"
				copy("box.reg", "../../combinedObs")
				copy("box.reg", "../../")
			except:
				print "\nERROR copying the box.reg file. Make sure that you saved the region file as box.reg. Coordinates CIAO, format FK5"
			else:
				break
	else:
		os.chdir(os.getcwd() + "/" + str(obsID) + "/repro")
	
	print "\nPunlearning dmcopy"
	dmcopy.punlearn()

	print "\nRunning dmcopy to extract the remnant "
	evt2File = evt2File + "[sky=region(box.reg)]"
	evt2boxFile = evt2File[:int(evt2File.find("evt2") + 4)] + "_box.fits"
	dmcopy(evt2File, evt2boxFile)

	print "\n\nPoint source removal"
	print "\nCheck to see if the remnant has any point sources that need to be removed"
	Popen("ds9 " + evt2boxFile, shell=True).wait()
	ptsources = raw_input("Does the remnant have any point sources? (y/n) ").lower()

	if "y" in ptsources.lower():
		print "\nSave the point sources' region as ptsources.reg"
		Popen("ds9 " + evt2boxFile, shell=True).wait()
		while True:
			try:
				print "\nPunlearning dmcopy"
				dmcopy.punlearn()
				evt2boxPtFile = evt2boxFile[:int(evt2boxFile.find("_box") + 4)] + "_ptsrcsfree" + ".fits"
				print "\nRunning dmcopy to remove all the point sources"
				dmcopy(evt2boxFile + "[exclude sky=region(ptsources.reg)]", evt2boxPtFile)
			except:
				print "\nERROR running dmcopy. Make sure to save the region as ptsources.reg, coordinates CIAO, format FK5"
				Popen("ds9 " + evt2boxFile, shell=True).wait()
			else:
				break
	else:
		evt2boxPtFile = evt2boxFile

	evt2bkgFile = evt2File[:int(evt2File.find("evt2") + 4)] + "_bkg.fits"

	print "\n\nBackground flare removal"
	print "\nSelect all the bright regions (including the SNR) for getting the background and save the regions as sources.reg"
	Popen("ds9 " + evt2boxPtFile, shell=True).wait()

	while True:
		try:
			print "\nPunlearning dmcopy"
			dmcopy.punlearn()
			dmcopy(evt2boxPtFile + "[exclude sky=region(sources.reg)]", evt2bkgFile)
		except:
			print "\nERROR running dmcopy. Make sure you saved the sources.reg region properly with coordinates CIAO, format FK5"
			Popen("ds9 " + evt2boxPtFile, shell=True).wait()
		else:
			break
	
	print "\n\nGenerating the lightcurve (do not forget to take a screenshot!)"
	print "\nPunlearning dmextract"
	dmextract.punlearn()

	print "\nSetting the input file " + evt2bkgFile + "[bin time=::259.28]"
	dmextract.infile = evt2bkgFile + "[bin time=::259.28]"

	print "\nSetting the output file " + evt2File[:int(evt2File.find("evt2") + 4)] + "_bg.lc"
	dmextract.outfile = evt2File[:int(evt2File.find("evt2") + 4)] + "_bg.lc"

	print "\nSetting the opt value to ltc1"
	dmextract.opt = "ltc1"

	print "\nExecuting dmextract"
	dmextract()

	print "\nRunning lc_sigma_clip on the background file"
	evt2lcBkg = evt2File[:int(evt2File.find("evt2") + 4)] + "_bg.lc"
	gtiFile = evt2File[:int(evt2File.find("epro") + 4)] + ".gti"
	lc_sigma_clip(evt2lcBkg, outfile=gtiFile, erase=False)
	raw_input("Hit enter after you are done taking the screenshot of the lightcurve")

	print "\nCreating the clean evt2 file"
	cleanevt2File = evt2File[:int(evt2File.find("epro") + 4)] + "_clean_evt2.fits"
	print "\nPunlearning dmcopy"
	dmcopy.punlearn()
	print "\nDmcopying the point source free file to create " + cleanevt2File
	dmcopy(evt2boxPtFile + "[@" + gtiFile + "]", cleanevt2File)

	for eachFile in os.listdir(os.path.dirname(os.path.realpath(__file__))):
		if "clean" in eachFile:
			cleanFiles[obsID] = eachFile
			copy(eachFile, "../../combinedObs/")
		if "bpix1" in eachFile:
			copy(eachFile, "../../combinedObs/")
			if "repro" not in eachFile:
				bpixFiles[obsID] = eachFile
		if "asol1" in eachFile:
			copy(eachFile, "../../combinedObs/")
			if "asol1.fits" in eachFile:
				asolFiles[obsID] = eachFile
		if "msk1.fits" in eachFile:
			copy(eachFile, "../../combinedObs/")
			mskFiles[obsID] = eachFile

	os.chdir("../../")

os.chdir(os.getcwd() + "/combinedObs")

for obsID in obsDirs:
	with open("ObsList.lis", "a") as obsLis:
		obsLis.write(cleanFiles[obsID] + "\n")
	with open("SEin.lis", "a") as SELis:
		SELis.write(cleanFiles[obsID] + "[sky=region(entire_snr.reg)]\n")
	with open("outroot.lis", "a") as outroot:
		outroot.write("integrated_spectrum/" + str(obsID) + "\n")
	with open("bkg.lis", "a") as bkgLis:
		bkgLis.write(cleanFiles[obsID] + "[sky=region(gen_bkg.reg)]\n")
	with open("asp.lis", "a") as aspLis:
		aspLis.write(asolFiles[obsID] + "\n")
	with open("msk.lis", "a") as mskLis:
		mskLis.write(mskFiles[obsID] + "\n")
	with open("badpix.lis", "a") as bpixLis:
		bpixLis.write(bpixFiles[obsID] + "\n")

reproject_obs.punlearn()
reproject_obs("@ObsList.lis", "reprojected_")

reprojectedFile = "reprojected_merged_evt.fits"
print"\nNow, we get the spectrum of the entire remnant"
print"\nSave the region covering the remnant as 'entire_snr.reg' and that of the background as 'gen_bkg.reg'"
Popen("ds9 " + reprojectedFile, shell=True).wait()

while True:
	try:
		print"\nPunlearning specextract"
		specextract.punlearn()
		with open("entire_snr.reg", "r") as region:
			region = region.read()
			if "polygon" not in region and "circle" not in region: raise Exception()
		print "\nRunning specextract"
		specextract(infile="@SEin.lis", outroot="@outroot.lis", bkgfile="@bkg.lis", asp="@asp.lis", mskfile="@msk.lis",  badpixfile="@badpix.lis", weight=True, correct=False, combine=True, grouptype="NUM_CTS", binspec=20, verbose=2, clobber=True)
	except:
		print "\nERROR running specextract. Make sure you properly save the regions entire_snr.reg and gen_bkg.reg"
		print "\nERROR running specextract. Make sure you properly save the regions entire_snr.reg and gen_bkg.reg. Also ascertain that the entire_snr is either a polygon or a circle"
		Popen("ds9 " + reprojectedFile, shell=True).wait()
	else:
		break


print "\nFiltering the event file to the good energy range"

good_energy = raw_input("Enter the range of good energy in the form 'low,high' in keV: ")

while True:
	try:
		energyLow = float(good_energy.split(',')[0])
		energyHigh = float(good_energy.split(',')[1])
	except:
		print "\nERROR extracting low and high energy ranges. Make sure you entered the good energy range in the right format 'low,high', where both low and high are numbers"
		good_energy = raw_input("\nEnter the range of good energy in the form 'low,high' in keV: ")
	else:
		break

print "\nRunning dmcopy to filter the file to the given energy range"

print "\nPunlearning dmcopy"
dmcopy.punlearn()

print "\nCreating the filtered .img file"
cleanReprojected = reprojectedFile + "[sky=region(box.reg)][energy=" + str(energyLow*1000) + ":" + str(energyHigh*1000) + "][bin sky=1]"
goodEnergyImgFile = reprojectedFile[:int(cleanReprojected.find("_evt") + 4)] + "_box_" + str(energyLow) + "to" + str(energyHigh) + "keV.img"
dmcopy(cleanReprojected, goodEnergyImgFile)

print "\nCopying the Clean Img file, " + goodEnergyImgFile + " to the main directory"
copy(goodEnergyImgFile, "../")

print "\nPunlearning dmcopy"
dmcopy.punlearn()

print "\nCreating the filtered .fits file"
cleanevt2FitsFile = cleanReprojected + "[sky=region(box.reg)][energy=" + str(energyLow*1000) + ":" + str(energyHigh*1000) + "]"
goodEnergyFitsFile = cleanReprojected[:int(cleanReprojected.find("lean") + 4)] + "_box_" + str(energyLow) + "to" + str(energyHigh) + "keV.fits"
dmcopy(cleanevt2FitsFile, goodEnergyFitsFile)

print "\nDetermining the position of the neutron star"
print "\nCreate a small circle where you want the neutron star to be and save it as neutron_star.reg, coordinates ciao, fk5"
Popen("ds9 " + goodEnergyImgFile, shell=True).wait()

print "\nReading the file neutron_star.reg for the coordinates"

while True:
	try:
		ns_position = open("neutron_star.reg")
	except:
		print "\nERROR opening neutron_star.reg. Make sure to save the file with the correct name"
		Popen("ds9 " + goodEnergyImgFile, shell=True).wait()
	else:
		break

ns_position_content = ns_position.read()
ra_ds9 = ns_position_content.split("(")[1].split(",")[0]
dec_ds9 = ns_position_content.split("(")[1].split(",")[1]
coordinates = ra_ds9 + "," + dec_ds9

print "\nChanging the coordinates to be used in the URL"
web_coord = coordinates.replace(":", "%3A")
web_coord = web_coord.replace(",", "%2C")
web_coord = web_coord.replace(" ", "+")

print "\nFetching the 3rd line of the coordinates titled 'RA (deg) DEC (deg) ' from http://www.astrouw.edu.pl/~jskowron/ra-dec/"
link = "http://www.astrouw.edu.pl/~jskowron/ra-dec/?q=" + web_coord
f = urllib.urlopen(link)
content = f.read()
RA = content[content.find("RA (deg) DEC (deg)"):content.find("l (deg) b (deg)")].split("<li>")[3].split("\n")[1].split()[1]
Dec = content[content.find("RA (deg) DEC (deg)"):content.find("l (deg) b (deg)")].split("<li>")[3].split("\n")[1].split()[3]

print "\nThe converted center coordinates in decimal degrees are: "
print "\nRA= " + str(RA)
print "\nDec= " + str(Dec)

print "\nChanging the coordinates format for the website"
ra_dec = RA + "," + Dec
ra_dec = ra_dec.replace(":", "%3A")
ra_dec = ra_dec.replace(",", "%2C")
ra_dec = ra_dec.replace(" ", "+")

print "\nChanging the directory to the main directory"
os.chdir("../")

print "\nTesting to see if the remnant is in our galaxy or not"

with open("plaw.p", "r") as plawGal:
	while True:
		try:
			plawGalContent = plawGal.read()
		except:
			raw_input("\nERROR reading plaw.p file, make sure it's present in the 'repro' directory")
		else:
			break
	if len(plawGalContent.split("\n")) > 10:
		notGalactic = True
	else:
		notGalactic = False

if notGalactic:
	col_dens = raw_input("Get the value of column density, 'DL >> Weighted average nH (cm**-2)', from: " + "https://heasarc.gsfc.nasa.gov/cgi-bin/Tools/w3nh/w3nh.pl?Entry=" + ra_dec + "&NR=GRB%2FSIMBAD%2BSesame%2FNED&CoordSys=Equatorial&equinox=2000&radius=1.00&usemap=1, get the coordinates given after 'Weighted average nH (cm**-2)' and enter the value (to the power 10^22) (phabs value): ")
else:
	col_dens = raw_input("The remnant is in our galaxy. Please enter the column density to it (in the power of 10^22) (phabs value)? ")

with open("plaw.p", "r") as plawFile, open("plaw_bb.p", "r") as plawBB:
	plawContent = plawFile.read()
	plawContent = plawContent.replace(plawContent.split("\n")[2].split()[4], col_dens)
	while True:
		try:
			plawBBContent = plawBB.read()
		except:
			raw_input("\nERROR reading plaw_bb.p file, make sure it's present in the 'repro' directory")
		else:
			break
	plawBBContent = plawBBContent.replace(plawBBContent.split("\n")[2].split()[4], col_dens)

with open("plaw.p", "w") as pFile, open("plaw_bb.p", "w") as pBFile:
	pFile.write(plawContent)
	pBFile.write(plawBBContent)

if notGalactic:
	with open("plaw.p", "r") as plawTest, open("plaw_bb.p", "r") as plawBTest:
		plawTest = plawTest.read()
		plawBTest = plawBTest.read()
	vphabs_dens = raw_input("Since the remnant is not in our galaxy, please enter the vphabs value (in 10^22)? ")
	with open("plaw.p", "r") as plawLines, open("plaw_bb.p", "r") as plawBLines:
		plawNHContent = plawTest.replace(plawTest.split("\n")[3].split()[4], vphabs_dens)
		plawBBNHContent = plawBTest.replace(plawBTest.split("\n")[3].split()[4], vphabs_dens)

	with open("plaw.p", "w") as plawpNH, open("plaw_bb.p", "w") as plawpBNH:
		plawpNH.write(plawNHContent)
		plawpBNH.write(plawBBNHContent)
else:
	print "\nSince the remnant is in our galaxy, we skip the step of writing the value of vphabs in the plaw.p & plaw_bb.p file"

print "\nMaking 'Powerlaw' & 'Blackbody' directories in " + os.getcwd() + "/combinedObs"
os.mkdir(os.getcwd() + "/combinedObs/" + "Powerlaw")
os.mkdir(os.getcwd() + "/combinedObs/" + "Blackbody")

exposure = raw_input("Enter the exposure time (in seconds): ")
TYear = raw_input("Enter the year of observation: ")
Tmonth = raw_input("Enter the month of observation: ")
TStart = str(TYear) + "." + str(float(Tmonth)/12)[str(float(Tmonth)/12).find(".")+1:str(float(Tmonth)/12).find(".")+2]
d = float(raw_input("Enter the distance to the remnant in 10 kpc: "))
normBValue = (100/(d**2))
marx_command = """marx SourceFlux=-1 SpectrumType="FILE" SpectrumFile="plawflux.tbl" ExposureTime=%s TStart=%s OutputDir=plaw GratingType="NONE" DetectorType="ACIS-S" DitherModel="INTERNAL" RA_Nom=%s Dec_Nom=%s Roll_Nom=50 SourceRA=%s SourceDEC=%s Verbose=yes mode=h""" % (exposure, TStart, RA, Dec, RA, Dec)

def simulate(model, model_file):
	if model=="Powerlaw":
		modelParam = "norm"
	else:
		modelParam = "kT"

	print "\n\n*****Starting %s Simulation*****" % (model)
	if notGalactic:
		if "b" in model_file:
			normCol = 22
		else:
			normCol = 21
	else:
		if "b" in model_file:
			normCol = 4
		else:
			normCol = 3

	if "b" in model_file:
		normBCol = normCol - 1

	while True:
		normValue = raw_input("Enter the %s value: " % modelParam)
		print "\nChecking to see if the same %s value has been used before" % (modelParam)
		dirFolder = os.getcwd() + "/combinedObs/" + model + "/" + normValue
		if (os.path.exists(dirFolder)):
			for i in xrange(sys.maxint):
				if (os.path.exists(dirFolder + "_" + str(i))):
					pass
				else:
					dirFolder = dirFolder + "_" + str(i)
					os.mkdir(dirFolder)
					break
		else:
			os.mkdir(dirFolder)
		print "\nCopying all the required files to the specified %s folder" % (modelParam)
		print goodEnergyImgFile + "\nbox.reg\nmarx.par\nmarxasp.par\nmarxpileup.par\nmarxflux\n" + model_file
		while True:
			try:
				copy(goodEnergyImgFile, dirFolder)
				copy("box.reg", dirFolder)
				copy("marx.par", dirFolder)
				copy("marxasp.par", dirFolder)
				copy("marxpileup.par", dirFolder)
				copy("marxflux", dirFolder)
				copy(model_file, dirFolder)
			except:
				raw_input("\nERROR copying files. Make sure that the directory where you have marx_simulation.py also contains " + goodEnergyImgFile + ", box.reg, marx.par, marxasp.par, marxpileup.par, marxflux & " + model_file)
			else:
				break
		os.chdir(dirFolder)
		isis_cmd = "/usr/local/soft/isis/1.6.2/bin/isis marxflux -e '[0.3:12.0:0.003]' %s plawflux.tbl" % (model_file)
		with open(model_file, "r") as normFile:
			normContent = normFile.read()
			normContent = normContent.replace(normContent.split("\n")[normCol].split()[4], normValue)
			if "b" in model_file:
				normContent = normContent.replace(normContent.split("\n")[normBCol].split()[4], str(normBValue))

		with open(model_file, "w") as nFile:
			nFile.write(normContent)

		while True:
			print "\nRunning isis command: " + isis_cmd
			Popen([isis_cmd], shell=True).wait()
			print "\nRunning the marx command: " + marx_command
			Popen(marx_command, shell=True).wait()
			re_marx = raw_input("Would you like to go ahead with this simulation? (y/n) ").lower()
			if "y" in re_marx.lower():
				break
			else:
				pass
		print "\nRunning marx2fits command"
		Popen("marx2fits plaw plaw_evt2.fits", shell=True).wait()
		print "\nRunning marxasp command"
		Popen('marxasp MarxDir="plaw" OutputFile="plaw_asol1.fits"', shell=True).wait()

		print "\nPunlearning dmcopy"
		dmcopy.punlearn()
		plaw_evt2_input = "plaw_evt2.fits[sky=region(box.reg)][energy=%d:%d][bin sky=1]" % (float(energyLow) * 1000, float(energyHigh) * 1000)
		plaw_evt2_output = "plaw_" + normValue + "_" + str(float(energyLow)) + "to" + str(float(energyHigh)) + "keV.img"
		print "\nRunning dmcopy with the input file " + plaw_evt2_input + " and output file " + plaw_evt2_output
		dmcopy(plaw_evt2_input, plaw_evt2_output)

		snrNS = plaw_evt2_output.replace("plaw_", "snr_ns_")
		print "\nPunlearning dmimgcalc"
		dmimgcalc.punlearn()
		print "\nRunning dmimgcalc to create " + snrNS
		dmimgcalc(infile=goodEnergyImgFile, infile2=plaw_evt2_output, outfile=snrNS, operation="add")

		print "Punlearning wavdetect"
		wavdetect.punlearn()
		print "\nRunning wavdetect"
		listFitsFile = "detected_sources_" + snrNS[:snrNS.find(".img")] + "_list.fits"
		scellFitsFile = "detected_sources_" + snrNS[:snrNS.find(".img")] + "_scell.fits"
		imageFitsFile = "detected_sources_" + snrNS[:snrNS.find(".img")] + "_image.fits"
		outputBkgFile = "detected_sources_" + snrNS[:snrNS.find(".img")] + "_bkg.fits"
		while True:
			try:
				wavScales = "1 2 4 8 16"
				scalesUser = str(raw_input("\nEnter the scales for wavdetect (default- 1 2 4 8 16, if you just hit enter): "))
				if scalesUser:
					wavScales = scalesUser
				print "\nScales being used for wavdetect are: " + wavScales
				wavdetect(infile=snrNS, outfile=listFitsFile, scellfile=scellFitsFile, imagefile=imageFitsFile, defnbkgfile=outputBkgFile, verbose=3, scales=wavScales, clobber=True)
			except:
				print "\nThere was an error running wavdetect, make sure you entered the right scales"
			else:
				break
		print "\nCheck to see if the point source has been detected or not by opening " + snrNS + " from Regions > Load Regions... > " + listFitsFile
		Popen("ds9 " + snrNS, shell=True).wait()
		if ("y" in raw_input("Has the point source been detected? (y/n) ").lower()):
			print """
If the point source has been detected, then double click on the circle of the point source
Note the center of this circle in x = and y = pixel coordinates (physical, degrees)
Look for the parameters for this circle in the list.fits file using the fits viewer (fv) program.
Note the sigma value of the point source, along with the number of photons detected and your %s value
""" % (modelParam)
			Popen("fv " + listFitsFile, shell=True).wait()
		go_again = raw_input("Would you like to run another simulation with a different %s value? (y/n) " % modelParam).lower()
		if ("y" in go_again.lower()):
			os.chdir("../../../")
			pass
		else:
			os.chdir("../../../")
			break

simulate("Powerlaw", "plaw.p")
simulate("Blackbody", "plaw_bb.p")
print "\nThank you for using my program, hopefully, it saved you a lot of time!"
