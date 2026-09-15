Data to accompany the eLife publication with the following authors and title:

Aneesha K. Suresh, James M. Goodman, Elizaveta V. Okorokova, Matthew T. Kaufman, Nicholas G. Hatsopoulos, & Sliman J. Bensmaia

Neural population dynamics in motor cortex are different for reach and grasp

These are datasets comprising cortical electrophysiological data from M1 and somatosensory cortices and kinematic data from monkeys performing separate grasping and reaching tasks. They are provided in .mat format, which can be read by MATLAB for data analysis. Note that these files contain variables formatted as "structs", which may cause some difficulties if using standard packages to import them into Python.

The data are organized into 6 datasets: two sets of reach-free grasping sessions (Dataset 1: 6 sessions; Dataset 2: 9 sessions) that are pooled and treated as sequentially-recorded units; two reach-free grasping sessions with simultaneously-recorded units (Dataset 3 and Dataset 4); and two center-out reaching sessions with simultaneously-recorded units (Dataset 5 and 6).

The experimental methods used to obtain these data are presented in the aforementioned publication. Briefly, the grasping datasets were recorded from Gray Matter electrode arrays (Datasets 1-2) or combinations of Utah and floating microelectrode arrays (Datasets 3-4) as monkeys grasped a variety of objects presented to their hands by an industrial robot. The animals were required to hold their arms stationary and not reach toward the objects. A Vicon camera system captured the positions of 30 reflective markers attached to various landmarks of the animal's hand. Joint angles and musculotendon lengths were then reconstructed using the positions of these markers and a musculoskeletal model of the hand implemented in OpenSim.

Each file specifies the data extracted from a single session in .mat format. The grasping data sessions of Datasets 1-4 contain the following variables:

JointAngle		...	Angles of the joints as obtained by inverse kinematics. Contains a cell array of trials. Each trial contains an N x d matrix, where N is the number of samples and d is the number of joints. All kinematic data fields follow a similar convention.
JointVelocity	... Angular velocities of those joints.
JointNames		...	Cellstring containing the labels of the joints as implemented in the Opensim model we used.
MuscleLength	...	The strain of each muscle obtained by inverse kinematics. Note that Dataset 3 lacks muscle reconstructions.
MuscleRate		...	The strain rate of those muscles.
MuscleNames		...	Cellstring containing the labels of the muscles as implemented in the Opensim model.
TimeBins		...	Cell of vectors indicating the rightward edges of bins during which each frame of kinematic data was recorded. These are sampled at 100 Hz for Datasets 1,2, and 4, and 250 Hz for dataset 3. Each cell corresponds to a trial in the kinematic data.
SpikeTimes		...	Contains a struct with fields indicating the areas we recorded from in a given session. Note that area3a and area2 correspond to distinct sub-regions of somatosensory cortex (denoted by their Brodmann area distinctions). cM1 and rM1 indicate caudal and rostral subdivisions of M1, respectively. "cutaneous" indicates units recorded from areas 3b or 1 that exhibited primarily tactile receptive fields, which were not of particular interest for this study and therefore not identified with more precision. Within each field is a cell array where each element is a trial. Within each trial is another cell with an element for each unit recorded from that area, and within each of those cells is a vector of spike times relative to the start of recording (lined up precisely with the start of the "TimeBins" field).
SpikeCounts		...	These are the binned spike counts. Contains the same subfields as SpikeTimes. Within each of these subfields is a cell array formatted similarly to the kinematic data: each cell is a trial, within each cell is a matrix where each row is a kinematic sample and each column is a unit from SpikeTimes.
Electrodes		...	These indicate the electrode number (first column) and unit ID within that electrode (second column) of each unit. Has the same number of rows as the matrices of SpikeCounts have columns.
EventTimes		... Timing of events. "WristStartMove" corresponds to the start of movement used in the publication; "MaxApp" (sic) to maximum aperture; and "FingerGrasp" to the grasp event used in the publication.
ObjectName		...	The name of the object presented on each trial.
ObjectInd		...	The numeric index assigned to each object, based on alphabetic order.
AnimalName		...	The name of the animal as given in Table 1 of Supplementary File 1.
SessionNumber	...	The number of the session
SamplingRate	... The sampling rate of the kinematics, in Hz.
TrialCount		... The number of trials in the session.
DatasetName		...	The name of the dataset corresponding with Table 1 of Supplementary File 1.


The reaching datasets of Datasets 5-6 come from a different experiment entirely. Units were recorded from M1 as monkeys performed a center-out reaching task to 8 targets using a Kinarm. The formatting of these datasets is also different.

In dataset 5, the following variables are of note:

x		...	The x-coordinate of the endpoint (hand) during the task. One continuous stream of values sampled at 500 Hz.
y		...	The y-coordinate.
th1		...	When given, indicates the planar shoulder angle in radians.
th2		...	When given, indicates the planar elbow angle in radians.
spikes  ...	A (nchannels)x1 cell array where each cell contains a (nunits)x1 cell array, and within each of these is a list of all spike times within the session.

Additionally, in dataset 5, event times can be found in the following cell arrays:
instr_cell	...	timing of instruction cue
go_cell		... timing of go cue
stmv_cell	...	timing of the start of movement
endmv_cell	...	timing of the end of movement

Each of these cells contains 8 elements, each corresponding to a distinct reaching direction (spanning 0-315 degrees, separated by 45 degrees each).

In dataset 6, the following fields are of note:
kin 		...	contains the x- and y-coordinates of the endpoint (hand) during the task, as well as their velocities. Contains 3 fields itself: "binned", where the data are filtered and downsampled to 20 Hz; "info", which contains information about the binning and about the size of the animal's arm; and "raw", which gives the raw x and y positions at their original sampling rate (500 Hz).
spikes 		...	same information and format as given in dataset 5.
events 		... struct that gives event times (e.g., the starts and ends of movement), sorted by which trials were associated with which reaching directions.


We also include the latent factors produced by LFADS to assist in reproducing results dependent upon them. These should be located in the file lfads_data.mat. In this file is a MATLAB struct named "Data" containing two subfields: grasp and reach.

The "grasp" subfield contains a 2x1 struct. The first element corresponds to Monkey 3, Dataset 3. The second element corresponds to Monkey 1, Dataset 4.
The "reach" subfield also contains a 2x1 struct. The first element corresponds to Monkey 4, Dataset 5. The second element corresponds to Monkey 5, Dataset 6.

The subfields of each of these structs are as follows:
time: in milliseconds, the rightmost edges of the bins into which spike count, firing rate, and latent factor data are sorted. For grasping datasets, neural activity is aligned to maximum aperture. In Monkey 3 Dataset 3, this corresponds to a window between -600 and +200 ms relative to maximum aperture. In Monkey 1 Dataset 4, this is a window between -800 and +400 relative to max aperture. However, the time values themselves count from the beginning of each window (600 ms prior to max aperture for Dataset 3 and 800 ms before max aperture for Dataset 4), so these times need to be adjusted if one wishes time = 0 to correspond to the alignment (the exact time where maximum aperture occurred). In the reaching datasets, times are aligned to the start of movement and time = 0 indeed corresponds to the start of movement.

infRates: contains a tensor of size # of neurons x # of sample times x # of trials. contains the LFADS-estimated firing rate of each neuron at each sample time for each trial. Note that the full sample is taken for grasping datasets, but a random subsample containing 40 units is taken for each reaching datasets. In this way, the neuron count across both grasp and reach tasks is kept consistent, and any discrepancies between the two cannot be explained trivially by the population size used to estimate LFADS factors.

conditionIDs: the label assigned to each experimental condition. For grasp, there are 35 labels, one for each object (or more precisely, each unique object-orientation combination) that the animal grasped. These correspond with the ObjectInd field of the previous data structures. For reach, there are 8 labels, one for each reaching direction. These start from 1 for 0 degrees (rightward reach), 2 for a 45 degree reach (rightward and outward reach), 3 for a 90 degree reach (outward reach), and so on through 8 for 315 degrees (rightward and inward reach).

rawCounts: binned spike counts. Same size as infRates.

ninWidthMs:	number of milliseconds contained within each bin.

nFactors: number of latent factors inferred by LFADS.

nNeurons: the number of units used to infer LFADS rates and latent factors.

T: the number of time bins.

nTrials: the number of trials fit by the LFADS model.

factors: an nFactors x T x nTrials array containing the values of the latent factors from LFADS. If one considers LFADS as an autoencoder, these correspond to the values in each of the output nodes of the encoder, before they are passed through the decoder to estimate the firing rate data.
