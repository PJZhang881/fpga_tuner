AUTODMP_BASE_CONFIG = {
    # Input files (Bookshelf format)
    "scl_file": "",
    "instance_file": "",
    "pin_file": "",
    "net_file": "",
    "routing_file": "",
    "util_file": "",
    "pickle_file": "",
    "load_pickle": 0,
    "aux_input": "",
    
    # Interchange Format (alternative to Bookshelf)
    "interchange_device": "",
    "interchange_netlist": "",
    
    # GPU settings
    "gpu": 1,
    
    # Bin settings
    "num_bins_x": 512,
    "num_bins_y": 512,
    
    # Global placement stages (required)
    "global_place_stages": [
        {
            "num_bins_x": 512,
            "num_bins_y": 512,
            "iteration": 2000,
            "learning_rate": 0.01,
            "learning_rate_decay": 1.0,
            "wirelength": "weighted_average",
            "optimizer": "nesterov",
            "Llambda_density_weight_iteration": 1,
            "Lsub_iteration": 1,
        }
    ],
    # Density settings
    "target_density": 1.0,
    "density_weight": 8e-5,
    
    # Random seed
    "random_seed": 1000,
    
    # Output settings
    "result_dir": "results",
    
    # Scale factor
    "scale_factor": 0.0,
    
    # Net settings
    "ignore_net_degree": 3000,
    
    # Global placement settings
    "gp_noise_ratio": 0.025,
    "enable_fillers": 1,
    "global_place_flag": 1,
    "legalize_flag": 1,
    "stop_overflow": 0.1,
    
    # Data type
    "dtype": "float32",
    
    # External detailed placement
    "detailed_place_engine": "",
    "detailed_place_command": "-nolegal -nodetail",
    
    # Plotting
    "plot_flag": 0,
    
    # RePlAce settings
    "RePlAce_ref_hpwl": 350000,
    "RePlAce_LOWER_PCOF": 0.95,
    "RePlAce_UPPER_PCOF": 1.05,
    
    # Gamma (elfPlace wirelenGamma)
    "gamma": 5.0,
    
    # Initialization
    "random_center_init_flag": 1,
    
    # Net sorting
    "sort_nets_by_degree": 0,
    
    # Threading
    "num_threads": 8,
    
    # Dump flags
    "dump_global_place_solution_flag": 0,
    "dump_legalize_solution_flag": 0,
    
    # Routability optimization
    "routability_opt_flag": 0,
    "route_num_bins_x": 512,
    "route_num_bins_y": 512,
    "node_area_adjust_overflow": 0.15,
    "max_num_area_adjust": 3,
    "adjust_resource_area_flag": 1,
    "adjust_route_area_flag": 1,
    "adjust_pin_area_flag": 1,
    "area_adjust_stop_ratio": 0.01,
    "route_area_adjust_stop_ratio": 0.01,
    "pin_area_adjust_stop_ratio": 0.05,
    "unit_horizontal_capacity": 209,
    "unit_vertical_capacity": 239,
    "unit_pin_capacity": 50,
    "max_route_opt_adjust_rate": 2.0,
    "route_opt_adjust_exponent": 2.0,
    "pin_stretch_ratio": 1.414213562,
    "max_pin_opt_adjust_rate": 1.5,
    "ffPinWeight": 3.0,
    
    # Deterministic flag
    "deterministic_flag": 1,
    
    # Interchange Format
    "enable_if": 0,
    
    # Site routing
    "enable_site_routing": 0,
    
    # IO placement
    "io_pl": "",
    
    # Timing driven placement
    "timing_driven_flag": 0,
    "timing_iteration_overflow": 0.15,
    "max_num_timing_iteration": 20,
    "timing_interval": 5,
    "criticality_exponent": 9.0,
    "beta_ratio": 1.1,
    "inflation_ratio": 1.0,
    "enableTimingPreclustering": 0,
    "lg_alpha": 0.2,
    "lg_beta": 0.1,
    
    # Output file flags
    "write_tcl_flag": 0,
    "write_io_placement_flag": 0,
}


# Cost ratio for unfinished AutoDMP runs
AUTODMP_BAD_RATIO = 10


# Base PPA: HPWL, RSMT, Congestion, Density
AUTODMP_BASE_PPA = {
    "FPGA_example1": {
        "hpwl": 1.1e4,
        "density": 0.60,  #待定
        "runtime": 420,
    },
    "FPGA_example2": {
        "hpwl": 1.37e9,
        "density": 0.60,
        "runtime": 300,
    },
    "FPGA_example3": {
        "hpwl": 1.37e9,
        "density": 0.60,
        "runtime": 300,
    },
    "FPGA_example4": {
        "hpwl": 1.37e9,
        "density": 0.60,
        "runtime": 300,
    },
}

# Best found parameters (optional)
# This dictionary stores the best hyperparameters found through tuning for specific designs.
# You can add entries here after running hyperparameter optimization, or provide a JSON file path
# in default_config["reuse_params"] to load best parameters from a file.
#
# Note: These should be optimized values from tuning runs, not just default configurations.
# The values below are based on the provided configuration for FPGA_example1, but should be
# updated after actual tuning to reflect the best found parameters.
AUTODMP_BEST_CFG = {
    "FPGA_example1": {
        # Global placement stage parameters (with GP_ prefix)
        "GP_num_bins_x": 512,
        "GP_num_bins_y": 512,
        "GP_learning_rate": 0.01,
        "GP_wirelength": "weighted_average",
        "GP_optimizer": "nesterov",
        "GP_learning_rate_decay": 1.0,  # Not in provided config, using default
        "GP_Llambda_density_weight_iteration": 1,  # Not in provided config, using default
        "GP_Lsub_iteration": 1,  # Not in provided config, using default
        
        # Density and overflow parameters
        "target_density": 1.0,
        "density_weight": 8e-5,
        "stop_overflow": 0.1,  # Not in provided config, using default from AUTODMP_BASE_CONFIG
        
        # RePlAce parameters (not in provided config, using defaults)
        "RePlAce_ref_hpwl": 350000,
        "RePlAce_LOWER_PCOF": 0.95,
        "RePlAce_UPPER_PCOF": 1.05,
        
        # Gamma parameter (not in provided config, using default)
        "gamma": 5.0,
    },
}
