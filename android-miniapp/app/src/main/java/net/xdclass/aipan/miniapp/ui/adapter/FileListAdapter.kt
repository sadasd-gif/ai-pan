package net.xdclass.aipan.miniapp.ui.adapter

import android.view.LayoutInflater
import android.view.ViewGroup
import androidx.recyclerview.widget.DiffUtil
import androidx.recyclerview.widget.ListAdapter
import androidx.recyclerview.widget.RecyclerView
import net.xdclass.aipan.miniapp.databinding.ItemFileBinding
import net.xdclass.aipan.miniapp.data.model.FileItem

/**
 * 文件列表适配器
 */
class FileListAdapter(
    private val onItemClick: (FileItem) -> Unit,
    private val onItemLongClick: (FileItem) -> Boolean
) : ListAdapter<FileItem, FileListAdapter.FileViewHolder>(FileDiffCallback()) {

    override fun onCreateViewHolder(parent: ViewGroup, viewType: Int): FileViewHolder {
        val binding = ItemFileBinding.inflate(
            LayoutInflater.from(parent.context),
            parent,
            false
        )
        return FileViewHolder(binding)
    }

    override fun onBindViewHolder(holder: FileViewHolder, position: Int) {
        holder.bind(getItem(position))
    }

    inner class FileViewHolder(
        private val binding: ItemFileBinding
    ) : RecyclerView.ViewHolder(binding.root) {

        fun bind(file: FileItem) {
            binding.tvFileName.text = file.fileName
            
            // 设置图标
            binding.tvFileIcon.text = if (file.isFolder()) {
                "📁"
            } else {
                file.getFileTypeIcon()
            }
            
            // 设置文件大小和时间
            if (file.isFolder()) {
                binding.tvFileInfo.text = file.createTime
            } else {
                binding.tvFileInfo.text = "${file.getFormattedSize()} · ${file.createTime}"
            }
            
            // AI标签显示
            if (!file.aiCategory.isNullOrEmpty()) {
                binding.tvAiTag.visibility = android.view.View.VISIBLE
                binding.tvAiTag.text = "🤖 ${file.aiCategory}"
            } else {
                binding.tvAiTag.visibility = android.view.View.GONE
            }
            
            // 点击事件
            binding.root.setOnClickListener {
                onItemClick(file)
            }
            
            binding.root.setOnLongClickListener {
                onItemLongClick(file)
            }
        }
    }

    class FileDiffCallback : DiffUtil.ItemCallback<FileItem>() {
        override fun areItemsTheSame(oldItem: FileItem, newItem: FileItem): Boolean {
            return oldItem.id == newItem.id
        }

        override fun areContentsTheSame(oldItem: FileItem, newItem: FileItem): Boolean {
            return oldItem == newItem
        }
    }
}