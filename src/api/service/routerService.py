from src.routing.route_manager import RouteManager

class RouterService:
    @staticmethod
    def get_optimized_path(kml_file, height, optimizer, start=0, num_ants=50, max_iter=200, 
                        alpha=1, beta=2, rho=0.1, q=100, theta_max=180 ,pop_size=50, 
                        max_gen=200, mutation_rate=0.1, crossover_rate=0.8):
        try:

            if optimizer == "aco":
                route_manager = RouteManager(kml_file=kml_file, height=height, optimizer=optimizer, start=start, 
                                            num_ants=num_ants, max_iter=max_iter, alpha=alpha, beta=beta, rho=rho,
                                            q=q, theta_max=theta_max)
            
            if optimizer == "ga":
                route_manager = RouteManager(kml_file=kml_file, height=height, optimizer=optimizer, start=start, max_iter=max_iter,
                                            alpha=alpha, beta=beta, pop_size=pop_size, max_gen=max_gen, mutation_rate=mutation_rate, 
                                            crossover_rate=crossover_rate, theta_max=theta_max)
            
            route_manager.get_coordinates()
            path, length = route_manager.optimize_route()
            
            data = route_manager.export_path_for_simulation(path)

            return data, length
        except Exception as e:
            raise