package net.xdclass.aipan.miniapp.ui.main

import android.content.Intent
import android.os.Bundle
import android.view.Menu
import android.view.MenuItem
import android.widget.Toast
import androidx.appcompat.app.AlertDialog
import androidx.appcompat.app.AppCompatActivity
import androidx.lifecycle.lifecycleScope
import androidx.recyclerview.widget.LinearLayoutManager
import kotlinx.coroutines.launch
import net.xdclass.aipan.miniapp.R
import net.xdclass.aipan.miniapp.databinding.ActivityMainBinding
import net.xdclass.aipan.miniapp.data.model.FileItem
import net.xdclass.aipan.miniapp.data.repository.AuthRepository
import net.xdclass.aipan.miniapp.data.repository.FileRepository
import net.xdclass.aipan.miniapp.ui.ai.AIClassificationActivity
import net.xdclass.aipan.miniapp.ui.auth.LoginActivity
import net.xdclass.aipan.miniapp.ui.upload.UploadActivity
import net.xdclass.aipan.miniapp.ui.adapter.FileListAdapter

/**
 * 主页面 - 文件列表
 */
class MainActivity : AppCompatActivity() {

    private lateinit var binding: ActivityMainBinding
    private val fileRepository = FileRepository()
    private lateinit var fileAdapter: FileListAdapter
    
    private var currentParentId: Long = 0
    private val navigationStack = mutableListOf<Pair<Long, String>>()

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        binding = ActivityMainBinding.inflate(layoutInflater)
        setContentView(binding.root)

        setupToolbar()
        setupRecyclerView()
        setupFab()
        setupSwipeRefresh()
        setupRecommendationButtons()
        
        loadFileList(currentParentId)
    }

    private fun setupToolbar() {
        setSupportActionBar(binding.toolbar)
        supportActionBar?.title = "我的文件"
    }

    private fun setupRecyclerView() {
        fileAdapter = FileListAdapter(
            onItemClick = { file ->
                if (file.isFolder()) {
                    navigateToFolder(file)
                } else {
                    showFileOptions(file)
                }
            },
            onItemLongClick = { file ->
                showFileMenu(file)
                true
            }
        )
        
        binding.recyclerView.apply {
            layoutManager = LinearLayoutManager(this@MainActivity)
            adapter = fileAdapter
        }
    }

    private fun setupFab() {
        binding.fabAdd.setOnClickListener {
            showAddMenu()
        }
    }

    private fun setupSwipeRefresh() {
        binding.swipeRefresh.setOnRefreshListener {
            loadFileList(currentParentId)
        }
    
    private fun setupRecommendationButtons() {
        // 猜你喜欢按钮
        binding.btnGuessYouLike.setOnClickListener {
            showGuessYouLike()
        }
        
        // 相关文档推荐按钮
        binding.btnRelatedDocs.setOnClickListener {
            showRelatedDocuments()
        }
    }
    }

    private fun loadFileList(parentId: Long) {
        binding.swipeRefresh.isRefreshing = true
        
        lifecycleScope.launch {
            val result = fileRepository.getFileList(parentId)
            binding.swipeRefresh.isRefreshing = false
            
            result.onSuccess { files ->
                fileAdapter.submitList(files)
                binding.tvEmpty.visibility = if (files.isEmpty()) {
                    android.view.View.VISIBLE
                } else {
                    android.view.View.GONE
                }
            }.onFailure { error ->
                Toast.makeText(this@MainActivity, "加载失败: ${error.message}", Toast.LENGTH_SHORT).show()
            }
        }
    }

    private fun navigateToFolder(folder: FileItem) {
        navigationStack.add(Pair(currentParentId, supportActionBar?.title.toString()))
        currentParentId = folder.id
        supportActionBar?.title = folder.fileName
        loadFileList(currentParentId)
    }

    private fun showAddMenu() {
        val options = arrayOf("新建文件夹", "上传文件")
        AlertDialog.Builder(this)
            .setTitle("选择操作")
            .setItems(options) { _, which ->
                when (which) {
                    0 -> showCreateFolderDialog()
                    1 -> navigateToUpload()
                }
            }
            .show()
    }

    private fun showCreateFolderDialog() {
        val input = android.widget.EditText(this)
        input.hint = "请输入文件夹名称"
        
        AlertDialog.Builder(this)
            .setTitle("新建文件夹")
            .setView(input)
            .setPositiveButton("创建") { _, _ ->
                val folderName = input.text.toString().trim()
                if (folderName.isNotEmpty()) {
                    createFolder(folderName)
                }
            }
            .setNegativeButton("取消", null)
            .show()
    }

    private fun createFolder(folderName: String) {
        lifecycleScope.launch {
            val result = fileRepository.createFolder(currentParentId, folderName)
            result.onSuccess {
                Toast.makeText(this@MainActivity, "创建成功", Toast.LENGTH_SHORT).show()
                loadFileList(currentParentId)
            }.onFailure { error ->
                Toast.makeText(this@MainActivity, "创建失败: ${error.message}", Toast.LENGTH_SHORT).show()
            }
        }
    }

    private fun navigateToUpload() {
        val intent = Intent(this, UploadActivity::class.java)
        intent.putExtra("parent_id", currentParentId)
        startActivity(intent)
    }

    private fun showFileOptions(file: FileItem) {
        val options = arrayOf("重命名", "移动", "删除", "AI分类")
        AlertDialog.Builder(this)
            .setTitle(file.fileName)
            .setItems(options) { _, which ->
                when (which) {
                    0 -> showRenameDialog(file)
                    1 -> Toast.makeText(this, "移动功能开发中", Toast.LENGTH_SHORT).show()
                    2 -> deleteFile(file)
                    3 -> classifyFile(file)
                }
            }
            .show()
    }

    private fun showFileMenu(file: FileItem) {
        showFileOptions(file)
    }

    private fun showRenameDialog(file: FileItem) {
        val input = android.widget.EditText(this)
        input.setText(file.fileName)
        input.selectAll()
        
        AlertDialog.Builder(this)
            .setTitle("重命名")
            .setView(input)
            .setPositiveButton("确定") { _, _ ->
                val newName = input.text.toString().trim()
                if (newName.isNotEmpty() && newName != file.fileName) {
                    renameFile(file.id, newName)
                }
            }
            .setNegativeButton("取消", null)
            .show()
    }

    private fun renameFile(fileId: Long, newName: String) {
        lifecycleScope.launch {
            val result = fileRepository.renameFile(fileId, newName)
            result.onSuccess {
                Toast.makeText(this@MainActivity, "重命名成功", Toast.LENGTH_SHORT).show()
                loadFileList(currentParentId)
            }.onFailure { error ->
                Toast.makeText(this@MainActivity, "重命名失败: ${error.message}", Toast.LENGTH_SHORT).show()
            }
        }
    }

    private fun deleteFile(file: FileItem) {
        AlertDialog.Builder(this)
            .setTitle("确认删除")
            .setMessage("确定要删除 ${file.fileName} 吗？")
            .setPositiveButton("删除") { _, _ ->
                lifecycleScope.launch {
                    val result = fileRepository.deleteFiles(listOf(file.id))
                    result.onSuccess {
                        Toast.makeText(this@MainActivity, "删除成功", Toast.LENGTH_SHORT).show()
                        loadFileList(currentParentId)
                    }.onFailure { error ->
                        Toast.makeText(this@MainActivity, "删除失败: ${error.message}", Toast.LENGTH_SHORT).show()
                    }
                }
            }
            .setNegativeButton("取消", null)
            .show()
    }

    private fun classifyFile(file: FileItem) {
        val intent = Intent(this, AIClassificationActivity::class.java)
        intent.putExtra("file_id", file.id)
    
    /**
     * 猜你喜欢 - AI智能推荐
     */
    private fun showGuessYouLike() {
        Toast.makeText(this, "🤖 正在加载AI推荐...", Toast.LENGTH_SHORT).show()
        
        lifecycleScope.launch {
            try {
                // 调用AI推荐接口（基于用户行为和文件分类）
                val result = fileRepository.getAIRecommendations()
                
                result.onSuccess { recommendations ->
                    if (recommendations.isEmpty()) {
                        Toast.makeText(this@MainActivity, "暂无推荐内容", Toast.LENGTH_SHORT).show()
                        return@onSuccess
                    }
                    
                    // 显示推荐对话框
                    showRecommendationDialog(
                        title = "🎯 猜你喜欢",
                        message = "根据您的使用习惯，为您推荐以下文件：",
                        files = recommendations
                    )
                }.onFailure { error ->
                    Toast.makeText(this@MainActivity, "推荐加载失败: ${error.message}", Toast.LENGTH_SHORT).show()
                }
            } catch (e: Exception) {
                Toast.makeText(this@MainActivity, "推荐功能异常", Toast.LENGTH_SHORT).show()
            }
        }
    }
    
    /**
     * 相关文档推荐 - 基于当前浏览的文件
     */
    private fun showRelatedDocuments() {
        Toast.makeText(this, "📚 正在查找相关文档...", Toast.LENGTH_SHORT).show()
        
        lifecycleScope.launch {
            try {
                // 获取当前文件夹的文件列表
                val currentFiles = fileAdapter.currentList
                
                if (currentFiles.isEmpty()) {
                    Toast.makeText(this@MainActivity, "当前文件夹为空", Toast.LENGTH_SHORT).show()
                    return@launch
                }
                
                // 选择最近查看的文件作为参考
                val referenceFile = currentFiles.firstOrNull { !it.isFolder() }
                
                if (referenceFile == null) {
                    Toast.makeText(this@MainActivity, "请先浏览一些文件", Toast.LENGTH_SHORT).show()
                    return@launch
                }
                
                // 调用相关文档推荐接口
                val result = fileRepository.getRelatedDocuments(referenceFile.id)
                
                result.onSuccess { relatedDocs ->
                    if (relatedDocs.isEmpty()) {
                        Toast.makeText(this@MainActivity, "暂无相关文档", Toast.LENGTH_SHORT).show()
                        return@onSuccess
                    }
                    
                    // 显示相关文档对话框
                    showRecommendationDialog(
                        title = "📚 相关文档推荐",
                        message = "与《${referenceFile.fileName}》相关的文档：",
                        files = relatedDocs
                    )
                }.onFailure { error ->
                    Toast.makeText(this@MainActivity, "推荐加载失败: ${error.message}", Toast.LENGTH_SHORT).show()
                }
            } catch (e: Exception) {
                Toast.makeText(this@MainActivity, "推荐功能异常", Toast.LENGTH_SHORT).show()
            }
        }
    }
    
    /**
     * 显示推荐文件对话框
     */
    private fun showRecommendationDialog(title: String, message: String, files: List<FileItem>) {
        val fileNames = files.map { file ->
            "${file.getFileTypeIcon()} ${file.fileName} (${file.getFormattedSize()})"
        }.toTypedArray()
        
        AlertDialog.Builder(this)
            .setTitle(title)
            .setMessage(message)
            .setItems(fileNames) { _, which ->
                val selectedFile = files[which]
                // 打开文件详情或下载
                showFileOptions(selectedFile)
            }
            .setPositiveButton("关闭", null)
            .show()
    }
        intent.putExtra("file_name", file.fileName)
        startActivity(intent)
    }

    override fun onCreateOptionsMenu(menu: Menu): Boolean {
        menuInflater.inflate(R.menu.menu_main, menu)
        return true
    }

    override fun onOptionsItemSelected(item: MenuItem): Boolean {
        return when (item.itemId) {
            R.id.action_search -> {
                Toast.makeText(this, "搜索功能开发中", Toast.LENGTH_SHORT).show()
                true
            }
            R.id.action_recycle -> {
                Toast.makeText(this, "回收站功能开发中", Toast.LENGTH_SHORT).show()
                true
            }
            R.id.action_logout -> {
                logout()
                true
            }
            else -> super.onOptionsItemSelected(item)
        }
    }

    private fun logout() {
        AlertDialog.Builder(this)
            .setTitle("退出登录")
            .setMessage("确定要退出登录吗？")
            .setPositiveButton("退出") { _, _ ->
                lifecycleScope.launch {
                    AuthRepository.logout()
                    startActivity(Intent(this@MainActivity, LoginActivity::class.java))
                    finish()
                }
            }
            .setNegativeButton("取消", null)
            .show()
    }

    override fun onBackPressed() {
        if (navigationStack.isNotEmpty()) {
            val (parentId, title) = navigationStack.removeLast()
            currentParentId = parentId
            supportActionBar?.title = title
            loadFileList(currentParentId)
        } else {
            super.onBackPressed()
        }
    }

    override fun onResume() {
        super.onResume()
        // 从上传页面返回时刷新列表
        loadFileList(currentParentId)
    }
}