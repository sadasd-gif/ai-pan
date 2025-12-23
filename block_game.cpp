#include <cstdio>
#include <vector>

using namespace std;

void solve() {
    int n, m, k;
    scanf("%d %d %d", &n, &m, &k);

    // 读入网格
    vector<vector<int>> grid(n, vector<int>(m));
    for (int i = 0; i < n; ++i) {
        for (int j = 0; j < m; ++j) {
            scanf("%d", &grid[i][j]);
        }
    }

    // 读入下落状态 (1-indexed)
    vector<int> b(k + 1);
    for (int i = 1; i <= k; ++i) {
        scanf("%d", &b[i]);
    }

    // 逐列处理
    for (int col = 0; col < m; ++col) {
        // 保存这一列的原始数据
        vector<int> original_col(n);
        for (int row = 0; row < n; ++row) {
            original_col[row] = grid[row][col];
        }
        
        // 新列：先全部清空
        vector<int> new_col(n, 0);
        
        // 第一步：放置所有固定方块（保持原位）
        for (int row = 0; row < n; ++row) {
            int val = original_col[row];
            if (val > 0 && b[val] == 0) {
                // 这是固定方块
                new_col[row] = val;
            }
        }
        
        // 第二步：让下落方块依次下落
        // 从上到下扫描原始列，遇到下落方块就让它下落
        for (int row = 0; row < n; ++row) {
            int val = original_col[row];
            if (val > 0 && b[val] == 1) {
                // 这是下落方块，让它下落
                // 从当前位置开始向下找第一个空位
                int target_row = row;
                while (target_row + 1 < n && new_col[target_row + 1] == 0) {
                    target_row++;
                }
                new_col[target_row] = val;
            }
        }
        
        // 写回网格
        for (int row = 0; row < n; ++row) {
            grid[row][col] = new_col[row];
        }
    }

    // 输出结果
    for (int i = 0; i < n; ++i) {
        for (int j = 0; j < m; ++j) {
            printf("%d", grid[i][j]);
            if (j < m - 1) printf(" ");
        }
        printf("\n");
    }
}

int main() {
    int T;
    scanf("%d", &T);
    while (T--) {
        solve();
    }
    return 0;
}