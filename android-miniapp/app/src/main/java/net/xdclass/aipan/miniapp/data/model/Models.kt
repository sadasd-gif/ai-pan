package net.xdclass.aipan.miniapp.data.model

import com.google.gson.annotations.SerializedName

/**
 * 通用API响应
 */
data class ApiResponse<T>(
    val code: Int,
    val msg: String?,
    val data: T?
)

// ============ 认证相关 ============

data class RegisterRequest(
    val username: String,
    val password: String,
    val phone: String? = null,
    val email: String? = null
)

data class LoginRequest(
    val username: String,
    val password: String
)

data class LoginResponse(
    val token: String,
    val accountId: Long,
    val username: String,
    val role: Int
)

// ============ 文件相关 ============

data class FileItem(
    val id: Long,
    @SerializedName("account_id")
    val accountId: Long,
    @SerializedName("file_id")
    val fileId: Long?,
    @SerializedName("parent_id")
    val parentId: Long,
    @SerializedName("file_name")
    val fileName: String,
    @SerializedName("folder_type")
    val folderType: Int,
    @SerializedName("file_size")
    val fileSize: Long?,
    @SerializedName("file_type")
    val fileType: Int?,
    @SerializedName("file_cover")
    val fileCover: String?,
    @SerializedName("create_time")
    val createTime: String,
    @SerializedName("update_time")
    val updateTime: String?,
    @SerializedName("del_flag")
    val delFlag: Int,
    
    // AI分类相关
    @SerializedName("ai_category")
    val aiCategory: String?,
    @SerializedName("ai_tags")
    val aiTags: String?,
    @SerializedName("ai_summary")
    val aiSummary: String?,
    @SerializedName("classification_status")
    val classificationStatus: Int?
) {
    fun isFolder() = folderType == 1
    
    fun getFormattedSize(): String {
        if (fileSize == null || fileSize == 0L) return "0 B"
        val units = arrayOf("B", "KB", "MB", "GB", "TB")
        var size = fileSize.toDouble()
        var unitIndex = 0
        while (size >= 1024 && unitIndex < units.size - 1) {
            size /= 1024
            unitIndex++
        }
        return String.format("%.2f %s", size, units[unitIndex])
    }
    
    fun getFileTypeIcon(): String {
        return when (fileType) {
            1 -> "📄" // 文档
            2 -> "🖼️" // 图片
            3 -> "🎵" // 音频
            4 -> "🎬" // 视频
            5 -> "📦" // 压缩包
            else -> "📎" // 其他
        }
    }
}

data class CreateFolderRequest(
    @SerializedName("parent_id")
    val parentId: Long,
    @SerializedName("folder_name")
    val folderName: String
)

data class RenameFileRequest(
    @SerializedName("file_id")
    val fileId: Long,
    @SerializedName("new_name")
    val newName: String
)

data class FolderTreeNode(
    val id: Long,
    @SerializedName("parent_id")
    val parentId: Long,
    @SerializedName("file_name")
    val fileName: String,
    val children: List<FolderTreeNode>?
)

data class BatchFileRequest(
    @SerializedName("file_ids")
    val fileIds: List<Long>,
    @SerializedName("target_parent_id")
    val targetParentId: Long? = null
)

// ============ 文件上传相关 ============

data class SecondUploadRequest(
    @SerializedName("parent_id")
    val parentId: Long,
    val filename: String,
    @SerializedName("file_md5")
    val fileMd5: String,
    @SerializedName("total_size")
    val totalSize: Long
)

data class ChunkInitRequest(
    @SerializedName("parent_id")
    val parentId: Long,
    val filename: String,
    val identifier: String,
    @SerializedName("total_size")
    val totalSize: Long,
    @SerializedName("chunk_size")
    val chunkSize: Long
)

data class ChunkUploadInfo(
    val identifier: String,
    @SerializedName("upload_id")
    val uploadId: String,
    @SerializedName("chunk_num")
    val chunkNum: Int,
    @SerializedName("uploaded_chunks")
    val uploadedChunks: List<Int>?
)

data class MergeChunkRequest(
    @SerializedName("parent_id")
    val parentId: Long,
    val filename: String,
    val identifier: String,
    @SerializedName("total_size")
    val totalSize: Long
)

// ============ 分享相关 ============

data class ShareItem(
    val id: Long,
    @SerializedName("account_id")
    val accountId: Long,
    @SerializedName("share_code")
    val shareCode: String,
    @SerializedName("share_type")
    val shareType: Int,
    @SerializedName("expire_time")
    val expireTime: String?,
    @SerializedName("create_time")
    val createTime: String,
    val status: Int
)

data class ShareDetail(
    val id: Long,
    @SerializedName("share_code")
    val shareCode: String,
    @SerializedName("share_type")
    val shareType: Int,
    @SerializedName("expire_time")
    val expireTime: String?,
    val files: List<FileItem>
)

data class CreateShareRequest(
    @SerializedName("file_ids")
    val fileIds: List<Long>,
    @SerializedName("share_day_type")
    val shareDayType: Int,
    @SerializedName("share_type")
    val shareType: Int,
    val code: String? = null
)

data class CheckShareRequest(
    @SerializedName("share_code")
    val shareCode: String,
    val code: String? = null
)

data class CancelShareRequest(
    @SerializedName("share_ids")
    val shareIds: List<Long>
)

// ============ AI功能相关 ============

data class ClassifyRequest(
    @SerializedName("file_id")
    val fileId: Long
)

data class ClassifyResult(
    val category: String,
    val tags: List<String>,
    val summary: String?,
    val confidence: Float
)

data class FileClassification(
    @SerializedName("file_id")
    val fileId: Long,
    @SerializedName("file_name")
    val fileName: String,
    val category: String,
    val tags: String,
    val summary: String?,
    @SerializedName("created_at")
    val createdAt: String
)

data class AutoProcessRequest(
    @SerializedName("file_id")
    val fileId: Long,
    val enabled: Boolean
)

// ============ Agent相关 ============

data class AgentChatRequest(
    val message: String,
    @SerializedName("conversation_id")
    val conversationId: String? = null
)

data class AgentChatResponse(
    val response: String,
    @SerializedName("conversation_id")
    val conversationId: String,
    val suggestions: List<String>?
)

data class AgentMessage(
    val role: String,
    val content: String,
    val timestamp: String
)

// ============ 本地数据模型 ============

data class UploadTask(
    val id: String,
    val filePath: String,
    val fileName: String,
    val fileSize: Long,
    val parentId: Long,
    var progress: Int = 0,
    var status: UploadStatus = UploadStatus.PENDING,
    var errorMessage: String? = null
)

enum class UploadStatus {
    PENDING,
    UPLOADING,
    SUCCESS,
    FAILED,
    CANCELLED
}