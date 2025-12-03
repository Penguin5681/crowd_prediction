import math

class ResourceOptimizer:
    def __init__(self):
        # Configuration for constraints and capacities
        self.config = {
            "security_staff": {"capacity_per_person": 500, "cost_per_shift": 1500}, # 1 guard per 500 people
            "medical_staff": {"capacity_per_person": 2000, "cost_per_shift": 3000},
            "sanitation_crew": {"capacity_per_person": 1000, "cost_per_shift": 1000},
            "max_density_safe": 2.0, # people per sqm
            "max_density_critical": 4.0
        }
        
        # Node capacities (sqm)
        self.node_capacities = {
            "Main Gate": 500,
            "North Gate": 300,
            "Parking Lot A": 5000,
            "Precinct Center": 2000
        }

    def generate_plan(self, forecast_data):
        """
        Generates a resource plan based on forecast data.
        forecast_data: list of dicts {site_id, node_id, predicted_count, ...}
        """
        plan = []
        
        for item in forecast_data:
            site = item['site_id']
            node = item['node_id']
            count = item['predicted_count']
            
            # 1. Safety Risk Assessment
            area = self.node_capacities.get(node, 1000) # Default 1000 sqm
            density = count / area
            
            risk_level = "Low"
            if density > self.config["max_density_critical"]:
                risk_level = "Critical"
            elif density > self.config["max_density_safe"]:
                risk_level = "High"
            elif density > self.config["max_density_safe"] * 0.7:
                risk_level = "Medium"
                
            # 2. Resource Allocation
            resources = {}
            for res_type, conf in self.config.items():
                if isinstance(conf, dict) and "capacity_per_person" in conf:
                    required = math.ceil(count / conf["capacity_per_person"])
                    # Min 1 staff if count > 0
                    if count > 0:
                        required = max(1, required)
                    
                    # Boost for high risk
                    if risk_level == "High":
                        required = math.ceil(required * 1.5)
                    elif risk_level == "Critical":
                        required = math.ceil(required * 2.0)
                        
                    resources[res_type] = required
            
            # 3. Actionable Recommendations
            actions = []
            if risk_level == "Critical":
                actions.append({
                    "action": f"CLOSE ENTRY at {node}",
                    "urgency": "Immediate",
                    "reason": f"Density {density:.2f} exceeds critical limit"
                })
                actions.append({
                    "action": f"Deploy Rapid Response Team to {node}",
                    "urgency": "Immediate",
                    "reason": "Crowd crush risk"
                })
            elif risk_level == "High":
                 actions.append({
                    "action": f"Restrict flow at {node}",
                    "urgency": "15 mins",
                    "reason": "Approaching unsafe density"
                })
            
            plan.append({
                "site_id": site,
                "node_id": node,
                "predicted_count": count,
                "risk_level": risk_level,
                "density": density,
                "resources_allocated": resources,
                "recommended_actions": actions
            })
            
        return plan

if __name__ == "__main__":
    # Test
    optimizer = ResourceOptimizer()
    test_forecast = [
        {"site_id": "Somnath", "node_id": "Main Gate", "predicted_count": 1200}, # High density (1200/500 = 2.4)
        {"site_id": "Somnath", "node_id": "Parking Lot A", "predicted_count": 500} # Low density
    ]
    plan = optimizer.generate_plan(test_forecast)
    import json
    print(json.dumps(plan, indent=2))
