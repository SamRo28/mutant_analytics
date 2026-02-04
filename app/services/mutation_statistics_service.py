import csv
import sys
from typing import List

ALIVE = "Alive"
DEAD = "Killed"

class MutationStatistics:
    def __init__(self, csv_path: str = None):
        """
        Inicializa la clase con una killing matrix.
        
        Args:
            csv_path: Ruta al archivo CSV con la killing matrix (opcional)
        """
        self.matrix: List[List[int]] = []
        self.mutant_ids: List[str] = []
        self.test_cols: List[str] = []
        
        if csv_path:
            self.load_killing_matrix(csv_path)
            
    def load_killing_matrix(self, csv_path: str):
        """Carga la killing matrix desde un archivo CSV."""
        with open(csv_path, newline="") as f:
            reader = csv.DictReader(f)
            rows = list(reader)

        meta_cols = {"Mutant ID", "Operator"}
        test_cols = [c for c in rows[0].keys() if c not in meta_cols]

        mutant_ids = []
        matrix = []

        for row in rows:
            mutant_ids.append(row["Mutant ID"])
            matrix.append([
                1 if row[test] == DEAD else 0
                for test in test_cols
            ])

        self.matrix = matrix
        self.mutant_ids = mutant_ids
        self.test_cols = test_cols

        return matrix, mutant_ids, test_cols


    # --------------------------------------------------
    # 1. Mutation Score
    # --------------------------------------------------

    def mutation_score(self):
        """Calcula el mutation score (porcentaje de mutantes matados)."""
        if not self.matrix:
            return {"percentage": 0.0, "killed": 0, "total": 0}
        
        killed = sum(1 for row in self.matrix if sum(row) > 0)
        total = len(self.matrix)
        percentage = killed / total if total > 0 else 0.0
        return {"percentage": percentage, "killed": killed, "total": total}


    # --------------------------------------------------
    # 2. Kill Rate por test
    # --------------------------------------------------

    def kill_rate_per_test(self):
        """Calcula el kill rate de cada test (cuántos mutantes mata cada test)."""
        if not self.matrix:
            return {}
        
        num_mutants = len(self.matrix)
        num_tests = len(self.matrix[0])

        stats = {}
        for j in range(num_tests):
            killed = sum(self.matrix[i][j] for i in range(num_mutants))
            test_name = self.test_cols[j] if j < len(self.test_cols) else str(j)
            percentage = killed / num_mutants if num_mutants > 0 else 0.0
            stats[test_name] = {"percentage": percentage, "killed": killed, "total": num_mutants}

        # Ordenar por porcentaje de mayor a menor
        sorted_stats = dict(sorted(stats.items(), key=lambda x: x[1]["percentage"], reverse=True))
        return sorted_stats


    # --------------------------------------------------
    # 3. Kill Rate por mutante
    # --------------------------------------------------

    def kill_rate_per_mutant(self):
        """Calcula el kill rate de cada mutante (por cuántos tests es matado)."""
        if not self.matrix:
            return {}
        
        num_tests = len(self.matrix[0])
        stats = {}

        for i, row in enumerate(self.matrix):
            killed = sum(row)
            mutant_id = self.mutant_ids[i] if i < len(self.mutant_ids) else str(i)
            percentage = killed / num_tests if num_tests > 0 else 0.0
            stats[mutant_id] = {"percentage": percentage, "killed": killed, "total": num_tests}

        # Ordenar por porcentaje de mayor a menor
        sorted_stats = dict(sorted(stats.items(), key=lambda x: x[1]["percentage"], reverse=True))
        return sorted_stats


    # --------------------------------------------------
    # 4. Mutantes casi nunca muertos
    # --------------------------------------------------

    def rarely_killed_mutants(self, threshold: float = 0.05):
        """Identifica mutantes que casi nunca son matados (kill rate <= threshold)."""
        if not self.matrix:
            return []
        
        # Crear lista con mutante_id y su porcentaje de muertes
        mutants_with_rate = []
        for i, row in enumerate(self.matrix):
            num_tests = len(row)
            if num_tests > 0:
                percentage = sum(row) / num_tests
                if percentage <= threshold:
                    mutants_with_rate.append((self.mutant_ids[i], percentage))
        
        # Ordenar por porcentaje de menor a mayor (primero el que menos ha muerto)
        mutants_with_rate.sort(key=lambda x: x[1])
        
        # Devolver solo los IDs ordenados
        return [mutant_id for mutant_id, _ in mutants_with_rate]


    # --------------------------------------------------
    # 5. Mutantes subsumidos
    # --------------------------------------------------

    def subsumed_mutants(self):
        """Identifica mutantes subsumidos (mutantes cuyo patrón de muerte está
        completamente contenido en otro mutante)."""
        if not self.matrix:
            return []
        
        subsumed = set()
        n = len(self.matrix)

        for i in range(n):
            for j in range(n):
                if i == j:
                    continue
                if all(self.matrix[i][k] <= self.matrix[j][k] for k in range(len(self.matrix[0]))):
                    subsumed.add(self.mutant_ids[i])
                    break

        return list(subsumed)


    # --------------------------------------------------
    # 6. Tests con muertes únicas
    # --------------------------------------------------

    def tests_with_unique_kills(self):
        """Identifica tests que matan mutantes de forma única."""
        if not self.matrix:
            return {}
        
        num_mutants = len(self.matrix)
        num_tests = len(self.matrix[0])

        unique_kills = {self.test_cols[j]: [] for j in range(num_tests)}

        for i in range(num_mutants):
            killers = [j for j in range(num_tests) if self.matrix[i][j] == 1]

            if len(killers) == 1:
                test_idx = killers[0]
                unique_kills[self.test_cols[test_idx]].append(self.mutant_ids[i])

        return unique_kills


# --------------------------------------------------
# Ejecución directa
# --------------------------------------------------

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Uso: python mutation_statistics.py killing_matrix.csv")
        sys.exit(1)

    stats = MutationStatistics(sys.argv[1])

    print("=== MUTATION TESTING STATISTICS ===")
    print()

    ms = stats.mutation_score()
    print(f"Mutation Score: {ms['percentage']:.4f} ({ms['killed']}/{ms['total']})")
    print()

    print("Kill Rate por test:")
    for test_name, data in stats.kill_rate_per_test().items():
        print(f"  Test {test_name}: {data['percentage']:.4f} ({data['killed']}/{data['total']})")
    print()

    print("Kill Rate por mutante:")
    for mutant_id, data in stats.kill_rate_per_mutant().items():
        print(f"  Mutant {mutant_id}: {data['percentage']:.4f} ({data['killed']}/{data['total']})")
    print()

    print("Mutantes casi nunca muertos (<= 5%):")
    print(stats.rarely_killed_mutants())
    print()

    print("Mutantes subsumidos:")
    print(stats.subsumed_mutants())
    print()

    print("Tests con muertes únicas:")
    unique = stats.tests_with_unique_kills()
    for test, muts in unique.items():
        if muts:
            print(f"  Test {test}: mata únicamente a mutantes {muts}")
