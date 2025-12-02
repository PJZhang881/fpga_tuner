##
# @file   Placer.py
# @author Yibo Lin (DREAMPlace), Rachel Selina Rajarathnam (DREAMPlaceFPGA)
# @date   Sep 2020
# @brief  Main file to run the entire placement flow. 
#

import matplotlib 
matplotlib.use('Agg')
import os
import sys 
import time 
import numpy as np 
import logging
import torch
# for consistency between python2 and python3
root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if root_dir not in sys.path:
	sys.path.append(root_dir)
import dreamplacefpga.configure as configure 
from Params import *
from PlaceDB import *
from NonLinearPlace import *
from IFWriter import * 
from Timer import *
import pdb 

def placeFPGA(params):
    """
    @brief Top API to run the entire placement flow. 
    @param params parameters 
    """
    assert (not params.gpu) or configure.compile_configurations["CUDA_FOUND"] == 'TRUE', \
            "CANNOT enable GPU without CUDA compiled"

    np.random.seed(params.random_seed)
    # Read Database
    start = time.time()
    placedb = PlaceDBFPGA()
    placedb(params) #Call function
    #logging.info("Reading database takes %.2f seconds" % (time.time()-start))

    if params.write_io_placement_flag:
        placedb.writeIOPlacement(params, 'place_io_cells.tcl')

    # Initialize timer
    timer = None
    if params.timing_driven_flag:
        timer = Timer(params, placedb)

    # Random Initial Placement 
    placer = NonLinearPlaceFPGA(params, placedb, timer)
    #logging.info("non-linear placement initialization takes %.2f seconds" % (time.time()-tt))
    metrics = placer(params, placedb)
    logging.info("Placement completed in %.2f seconds" % (time.time()-start))

    # write placement solution 
    path = "%s/%s" % (params.result_dir, params.design_name())
    if not os.path.exists(path):
        os.system("mkdir -p %s" % (path))
    if params.global_place_flag and params.legalize_flag == 0: ##Only global placement is run
        gp_out_file = os.path.join(path, "%s.gp.pl" % (params.design_name()))
        placedb.write(params, gp_out_file)
        
        ##Use elfPlace binary to run legalization and detatiled placement
        #elfPlace binary picks file named gp.pl in the current directory
        if os.path.exists("thirdparty/elfPlace_LG_DP"):
            cp_cmd = "cp %s gp.pl" %(gp_out_file)
            os.system(cp_cmd)
            out_file = os.path.join(path, "%s_final.%s" % (params.design_name(), params.solution_file_suffix()))
            cmd = "./thirdparty/elfPlace_LG_DP --aux %s --numThreads %s --pl %s" % (params.aux_input, params.num_threads, out_file)
            logging.info("Legalization and Detailed Placement run using elfPlace (CPU): %s" % (cmd))
            tt = time.time()
            os.system(cmd)
            logging.info("Legalization and detailed placement completed in %.3f seconds" % (time.time()-tt))
        else:
            logging.warning("External legalization & detailed placement engine NOT found at thirdparty/elfPlace_LG_DP")

    elif params.legalize_flag: ## Run both global placement and detailed placement
        final_out_file = os.path.join(path, "%s.final.%s" % (params.design_name(), params.solution_file_suffix()))
        placedb.writeFinalSolution(params, final_out_file)
        logging.info("Detailed Placement not run")

    if params.write_tcl_flag:
        placedb.writeTcl(params, 'place_cells.tcl')

    logging.info("Completed Placement in %.3f seconds" % (time.time()-start))

    if params.enable_if == 1:
        tt = time.time()
        logging.info("Start writing solution to Interchange Format(IF)")
        schema_dir = os.path.join(os.path.dirname(__file__), '../thirdparty/fpga-interchange-schema/interchange')
        db2phys = db_to_physicalnetlist(placedb, schema_dir, params.interchange_device)
        phys_netlist = db2phys.build_physicalnetlist(placedb, params)
        if_writer = IFWriter(schema_dir)
        physical_netlist = if_writer.build_IF(phys_netlist)
        if_file = os.path.join(path, "%s.phys" % (params.design_name()))
        if_writer.write_IF(physical_netlist, if_file)
        logging.info("Interchange Format(IF) Writer completed in %.3f seconds" % (time.time()-tt))
               

if __name__ == "__main__":
    """
    @brief main function to invoke the entire placement flow. 
    """
    logging.root.name = 'DREAMPlaceFPGA'
    logging.basicConfig(level=logging.INFO, format='[%(levelname)-7s] %(name)s - %(message)s', stream=sys.stdout)

    if len(sys.argv) < 2:
        logging.error("Input parameters required in json format")
    paramsArray = []
    for i in range(1, len(sys.argv)):
        params = ParamsFPGA()
        params.load(sys.argv[i])
        paramsArray.append(params)
    logging.info("Parameters[%d] = %s" % (len(paramsArray), paramsArray))

    #Settings to minimze non-determinism
    torch.backends.cudnn.deterministic = True
    torch.backends.cudnn.benchmark = False
    torch.backends.cudnn.enabled = False 
    torch.manual_seed(params.random_seed)
    np.random.seed(params.random_seed)
    #random.seed(params.random_seed)
    if params.gpu:
        torch.cuda.manual_seed_all(params.random_seed)
        torch.cuda.manual_seed(params.random_seed)

    # tt = time.time()
    for params in paramsArray: 
        placeFPGA(params)
    # logging.info("Completed Placement in %.3f seconds" % (time.time()-tt))


class PlacementEngine:
    """
    @brief PlacementEngine wrapper class for tuner compatibility
    Provides an interface for hyperparameter tuning with hpwl, density, and runtime as objectives
    """
    def __init__(self, params_dict):
        """
        @brief initialization
        @param params_dict dictionary of parameters
        """
        # Convert dictionary to ParamsFPGA object
        self.params = ParamsFPGA()
        self.params.fromJson(params_dict)
        
        # Initialize placedb and placer as None, will be set up in setup_rawdb
        self.placedb = None
        self.placer = None
        self.timer = None
        
    def setup_rawdb(self):
        """
        @brief Setup placement database
        """
        assert (not self.params.gpu) or configure.compile_configurations["CUDA_FOUND"] == 'TRUE', \
                "CANNOT enable GPU without CUDA compiled"
        
        np.random.seed(self.params.random_seed)
        # Read Database
        self.placedb = PlaceDBFPGA()
        self.placedb(self.params)  # Call function
        
        if self.params.write_io_placement_flag:
            self.placedb.writeIOPlacement(self.params, 'place_io_cells.tcl')
        
        # Initialize timer
        if self.params.timing_driven_flag:
            self.timer = Timer(self.params, self.placedb)
        
        # Initialize placer
        self.placer = NonLinearPlaceFPGA(self.params, self.placedb, self.timer)
        
    def update_params(self, params_dict):
        """
        @brief Update parameters
        @param params_dict dictionary of parameters to update
        """
        self.params.fromJson(params_dict)
        
    def run(self):
        """
        @brief Run placement and return results
        @return dictionary with hpwl, density, runtime metrics
        """
        if self.placedb is None or self.placer is None:
            raise RuntimeError("setup_rawdb() must be called before run()")
        
        # Record start time
        start_time = time.time()
        
        # Run placement
        metrics = self.placer(self.params, self.placedb)
        
        # Record end time
        runtime = time.time() - start_time
        
        # Extract final metrics
        # metrics is a list of lists of EvalMetricsFPGA objects
        # Get the last metric from the last stage
        if metrics and len(metrics) > 0:
            # Find the last non-empty metric
            final_metric = None
            for stage_metrics in reversed(metrics):
                if isinstance(stage_metrics, list) and len(stage_metrics) > 0:
                    for lambda_metrics in reversed(stage_metrics):
                        if isinstance(lambda_metrics, list) and len(lambda_metrics) > 0:
                            for sub_metric in reversed(lambda_metrics):
                                if hasattr(sub_metric, 'hpwl') and sub_metric.hpwl is not None:
                                    final_metric = sub_metric
                                    break
                            if final_metric is not None:
                                break
                    if final_metric is not None:
                        break
                elif hasattr(stage_metrics, 'hpwl') and stage_metrics.hpwl is not None:
                    final_metric = stage_metrics
                    break
            
            if final_metric is None:
                # Fallback: try to get any metric
                for stage_metrics in metrics:
                    if isinstance(stage_metrics, list):
                        for lambda_metrics in stage_metrics:
                            if isinstance(lambda_metrics, list) and len(lambda_metrics) > 0:
                                final_metric = lambda_metrics[-1]
                                break
                            elif hasattr(lambda_metrics, 'hpwl'):
                                final_metric = lambda_metrics
                                break
                        if final_metric is not None:
                            break
                    elif hasattr(stage_metrics, 'hpwl'):
                        final_metric = stage_metrics
                        break
            
            if final_metric is not None:
                # Extract hpwl
                hpwl = float(final_metric.hpwl.item()) if hasattr(final_metric.hpwl, 'item') else float(final_metric.hpwl)
                
                # Extract density (max_density)
                if final_metric.max_density is not None:
                    if hasattr(final_metric.max_density, 'max'):
                        density = float(final_metric.max_density.max().item()) if hasattr(final_metric.max_density.max(), 'item') else float(final_metric.max_density.max())
                    elif isinstance(final_metric.max_density, (list, tuple, np.ndarray)):
                        if len(final_metric.max_density) > 0:
                            density = float(max(final_metric.max_density))
                        else:
                            density = float('inf')
                    else:
                        density = float(final_metric.max_density)
                else:
                    density = float('inf')
                
                return {
                    "hpwl": hpwl,
                    "density": density,
                    "runtime": runtime
                }
        
        # If no metrics found, return infinity
        return {
            "hpwl": float('inf'),
            "density": float('inf'),
            "runtime": runtime
        }

