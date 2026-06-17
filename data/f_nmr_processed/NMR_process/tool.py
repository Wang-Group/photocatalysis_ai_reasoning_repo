import numpy as np 
from scipy import signal
from matplotlib import pyplot as plt
from scipy import interpolate
from scipy.signal import find_peaks

def interpolate_data(data):
    """
    interpolate data 
    Args:
        data: the data to be interpolated. data[:,0] should be x and data[:,1] should be y.
    Returns:
        the interpolated function
    """
    return interpolate.interp1d(data[:,0], data[:,1])

def cross_correlate(x, y):
    """
    calculate the lags for the highest correlation
    Args:
        x: the first series
        y: the second series
    returns:
        the number of index x should be shifted to get the highest correlation with y.
        e.g., if it is N(negative), x needs to be shifted abs(N) units to the right side.
    """
    correlation = signal.correlate(x-np.mean(x), y - np.mean(y), mode="full")
    lags = signal.correlation_lags(len(x), len(y), mode="full")
    lag = lags[np.argmax(abs(correlation))]
    return lag

def calculate_shift(data1,
                    data2,
                    x_range, 
                    cross_correlate_flag = True,
                    plot = True):
    """
    Args:
        data1: the first set of data
        data2: the second set of the data
        x_range: the range used to calcualte the shift
    return:
        shift: the shift data1 to overlap with data2
    """
    # calculate the shift
    if cross_correlate_flag:
        lag = cross_correlate(
            interpolate_data(data1)(x_range),
            interpolate_data(data2)(x_range))
        if lag>0:
            shift = - (x_range[abs(lag)] - x_range[0])
        else:
            shift = (x_range[abs(lag)] - x_range[0])
    else:
        shift =  - (data1[:,0][np.argmax(data1[:,1])] - data2[:,0][np.argmax(data2[:,1])])
    if plot:
        plt.plot(x_range + shift, interpolate_data(data1)(x_range), color = "red", label = "data1")
        plt.plot(x_range, interpolate_data(data2)(x_range), color = "blue", label = "data2")
        plt.legend()
        plt.show()
    return shift 

def low_pass_filter(wavelengths,intensities,fc=15):
    """
    To do:
        Use a low pass filter to deal with the read_in data.
    Args:
        wavelengths: the input wavelength.
        intensities: the corresponding intensities of UV-Vis.
        fc: frequency of low pass filter.
    Returns:
        series: the intensities passing through the low-pass filter.
    """
    fs = wavelengths.shape[0]  # Sampling frequency
    w = fc / (fs / 2) # Normalize the frequency
    b, a = signal.butter(5, w, 'low')
    series = signal.filtfilt(b, a, intensities)
    return series

# def plot_comparison(func1,
#                     func2,
#                     x_range,
#                     filter = 200,
#                     width_tol = 1e-2):
#     """
#     compare the NMR data before and after the reaction
#     Args:
#         func1: the interpolation function before experiments
#         func2: the interpolation function after experiments
#         x_range: the range of the NMR data
#         filter: the frequency for the low-pass filter to smooth the data
#     return:
#         peaks: the new peaks
#         _: the information of the new peaks
#     """
#     # get the peak positions of the data1 
#     passed_data = low_pass_filter(x_range, func1(x_range), filter)
#     x = passed_data
#     peaks, _ = find_peaks(passed_data, prominence=0.5, width = 4, rel_height = 1 - width_tol)

#     plt.figure(figsize= (8,8))
#     plt.plot(x_range, x,color = "red", label = "before reaction")
#     plt.plot(x_range[peaks], x[peaks], "x", color = "red")
#     location1 = x_range[peaks]

#     # get the peak positions of the data2
#     passed_data = low_pass_filter(x_range, func2(x_range), filter)
#     x = passed_data
#     peaks, _ = find_peaks(passed_data, prominence=0.5, width = 4, rel_height = 1 - width_tol)

#     plt.plot(x_range, x, color = "blue", label = "after reaction")
#     plt.plot(x_range[peaks], x[peaks], "x", color = "blue")
#     location2 = x_range[peaks]

#     # get the new peaks that emerged after the reaction
#     valid_peak = abs(location2.reshape(-1,1) - location1.reshape(1,-1)).min(axis = 1) > 0.15
#     plt.ylim(-1,20)
#     plt.xlim(x_range.min(),x_range.max())
#     plt.plot(x_range[peaks[valid_peak]], x[peaks[valid_peak]], "x", color = "black")
#     plt.legend()
#     plt.show()

#     # plot the peaks found after the reaction
#     plt.figure(figsize= (15,15))
#     plt.plot(x_range, x, color = "black", label = "after reaction")
#     plt.plot(x_range[peaks], x[peaks], "x", color = "black")
#     lines = np.unique(np.concatenate((_["left_bases"], _["right_bases"])))

#     # plt.vlines(x_range[lines],np.ones(lines.shape)*(x.min()-0.2),x[lines], color = "blue", alpha = 0.5)
#     # get the lines for width
#     left_lines = _["left_ips"]*(x_range.max() - x_range.min())/len(x_range) + x_range.min()
#     right_lines = _["right_ips"]*(x_range.max() - x_range.min())/len(x_range) + x_range.min()
#     # get the vertical lines according to the width
#     plt.vlines(left_lines,
#                np.ones(left_lines.shape)*(x.min()-0.2),
#                _["width_heights"], color = "red",alpha = 0.5)
    
#     plt.vlines(right_lines,
#                np.ones(right_lines.shape)*(x.min()-0.2),
#                _["width_heights"], color = "red",alpha = 0.5)
    
#     plt.ylim(-1,20)
#     plt.xlim(x_range.min(),x_range.max())
#     plt.hlines(_["width_heights"], 
#                left_lines, 
#                right_lines, 
#                color = "black")
#     plt.legend()
#     plt.show()

#     return peaks, _, valid_peak 

def plot_comparison_F(func1, func2, x_range, peak_prominence, filter = 200, width_tol = 1e-2, peak_shift_tol = 0.10, plot = True, pass_overlay = False, verbose = False):
    """
    compare the NMR data before and after the reaction
    Args:
        func1: the interpolation function before experiments
        func2: the interpolation function after experiments
        x_range: the range of the NMR data
        peak_prominence: the thresold to look for peaks
        filter: the frequency for the low-pass filter to smooth the data
    return:
        peaks: the new peaks
        _: the information of the new peaks
    """
    # get the peak positions of the data1 
    if filter is None:
        passed_data = func1(x_range)
    else:
        passed_data = low_pass_filter(x_range, func1(x_range), filter)
        
    x = passed_data
    peaks, _ = find_peaks(passed_data, prominence=peak_prominence, width = 4, rel_height = 1 - width_tol)

    plt.figure(figsize= (10,6))
    plt.plot(x_range, x,color = "red", label = "before reaction")
    plt.plot(x_range[peaks], x[peaks], "x", color = "red")
    location1 = x_range[peaks]

    # get the peak positions of the data2
    if filter is None:
        passed_data = func2(x_range)
    else:
        passed_data = low_pass_filter(x_range, func2(x_range), filter)

    x = passed_data
    peaks, _ = find_peaks(passed_data, prominence=peak_prominence, width = 4, rel_height = 1 - width_tol)

    plt.plot(x_range, x, color = "blue", label = "after reaction")
    plt.plot(x_range[peaks], x[peaks], "x", color = "blue")
    location2 = x_range[peaks]
    
    if pass_overlay:
        valid_peak = np.ones(len(location2), dtype = "bool")
    else:
        # get the new peaks that emerged after the reaction
        if len(location1)>0:
            valid_peak = np.ones(len(location2), dtype = "bool")
            for loction_1_tmp in location1:
                distance = abs(location2[valid_peak] - loction_1_tmp)
                if distance[np.argmin(distance)] < peak_shift_tol:
                    # print("add False")
                    # print(np.argmin(distance))
                    temp = valid_peak[valid_peak]
                    temp[np.argmin(distance)] = False
                    valid_peak[valid_peak] = temp
                    
                if sum(valid_peak) == 0:
                    break
        else:
            valid_peak = np.ones(len(location2), dtype = "bool")
        
    if verbose:
        print(location1)
        print(location2)
        print(valid_peak)
    plt.xlim(x_range.min(),x_range.max())
    plt.plot(x_range[peaks[valid_peak]], x[peaks[valid_peak]], "x", color = "black")
    plt.legend()
    
    if plot:
        plt.show()
    else:
        plt.close()

    # second plot 
      
    # plot the peaks found after the reaction
    plt.figure(figsize= (10,6))
    plt.plot(x_range, x, color = "black", label = "after reaction")
    plt.plot(x_range[peaks], x[peaks], "x", color = "black")
    # get the lines for width
    left_lines = _["left_ips"]*(x_range.max() - x_range.min())/len(x_range) + x_range.min()
    right_lines = _["right_ips"]*(x_range.max() - x_range.min())/len(x_range) + x_range.min()
    
    lines = np.unique(np.concatenate((left_lines,right_lines)))
    valid_left_lines = []
    valid_right_lines = []
    for x_peak in x_range[peaks]:
        left_x = abs(lines[lines<x_peak] - x_peak).argmin()
        right_x = abs(lines[lines>x_peak] - x_peak).argmin()
        valid_left_lines.append(
            lines[lines<x_peak][left_x]
        )
        valid_right_lines.append(
            lines[lines>x_peak][right_x]
        )
    valid_left_lines = np.array(valid_left_lines)
    valid_right_lines = np.array(valid_right_lines)
    
    # get the vertical lines according to the width
    plt.vlines(left_lines,
               np.ones(left_lines.shape)*(x.min()-0.2),
               _["width_heights"], color = "red",alpha = 0.5)
    
    plt.vlines(right_lines,
               np.ones(right_lines.shape)*(x.min()-0.2),
               _["width_heights"], color = "red",alpha = 0.5)
    
    plt.vlines(valid_left_lines,
               np.ones(valid_left_lines.shape)*(x.min()-0.2),
               _["width_heights"], color = "blue",alpha = 0.5)
    
    plt.vlines(valid_right_lines,
               np.ones(valid_right_lines.shape)*(x.min()-0.2),
               _["width_heights"], color = "blue",alpha = 0.5)
    
    plt.xlim(x_range.min(),x_range.max())
    plt.hlines(_["width_heights"], 
               left_lines, 
               right_lines, 
               color = "black")
    
    plt.hlines(0, 
               -1000, 
               +1000, 
               color = "black")
    
    plt.legend()
    if plot:
        plt.show()
    else:
        plt.close()

    return peaks, _, valid_peak, left_lines, right_lines, valid_left_lines, valid_right_lines

def integrate_ref(ref_peak_set, x_ref_range, func):
    """
    Calculate the mean intesnity of the internal reference of the NMR
    """
    intensity = func(x_ref_range)
    peak_index = (intensity[ref_peak_set[0]]).argmax()
    peak_x_max = ref_peak_set[-1][peak_index]
    peak_x_min = ref_peak_set[-2][peak_index]
    return intensity[(x_ref_range>peak_x_min)*(x_ref_range<peak_x_max)].mean()*(peak_x_max - peak_x_min)

def integrate_peak(func, x_consider_range, lower, upper):
    """
    integrate the intensity difference according to the function, original function, upper and lower boundary
    """
    intensity = func(x_consider_range).copy()
    intensity[intensity<0] = 0
    
    return intensity[(x_consider_range>lower)*(x_consider_range<upper)].mean()*(upper - lower)
