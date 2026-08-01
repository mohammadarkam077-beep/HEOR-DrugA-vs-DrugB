from dataclasses import dataclass

@dataclass
class Parameters:

    p_response_drug_a: float
    p_response_drug_b: float

    drug_a_cost: float
    drug_b_cost: float

    utility_response: float
    utility_progressed: float
    utility_dead: float

    cycle_length: int
    time_horizon: int

    discount_costs: float
    discount_qalys: float